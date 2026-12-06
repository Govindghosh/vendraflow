from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.ai_log import AIExecutionLog
from app.models.purchase_order import PurchaseOrder
from app.models.purchase_request import PRStatus, PurchaseRequest
from app.models.supplier import Supplier
from app.models.user import User, UserRole
from app.models.workflow import WorkflowRun, WorkflowRunStatus
from app.schemas.dashboard_obs import DashboardSummaryDTO, PendingHitlItemDTO


def get_dashboard_summary(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID | None,
) -> DashboardSummaryDTO:
    """Compute all 10 tenant-scoped Executive Dashboard KPIs deterministically."""
    allow_global = current_user.role == UserRole.SUPER_ADMIN and organization_id is None
    org_filter = None if allow_global else (organization_id or current_user.organization_id)

    pr_stmt = select(PurchaseRequest)
    if org_filter is not None:
        pr_stmt = pr_stmt.where(PurchaseRequest.organization_id == org_filter)
    if current_user.role == UserRole.EMPLOYEE:
        pr_stmt = pr_stmt.where(PurchaseRequest.requester_id == current_user.id)
    prs = list(db.execute(pr_stmt).scalars().all())

    pr_breakdown: dict[str, int] = {}
    pr_budget_map: dict[UUID, Decimal] = {}
    for pr in prs:
        key = pr.status.value
        pr_breakdown[key] = pr_breakdown.get(key, 0) + 1
        pr_budget_map[pr.id] = Decimal(str(pr.estimated_budget))

    sup_count_stmt = select(func.count()).select_from(Supplier).where(Supplier.is_active.is_(True))
    if org_filter is not None:
        sup_count_stmt = sup_count_stmt.where(Supplier.organization_id == org_filter)
    active_suppliers = int(db.execute(sup_count_stmt).scalar_one())

    po_stmt = select(PurchaseOrder)
    if org_filter is not None:
        po_stmt = po_stmt.where(PurchaseOrder.organization_id == org_filter)
    pos = list(db.execute(po_stmt).scalars().all())

    total_expenses = Decimal("0.00")
    total_savings = Decimal("0.00")
    for po in pos:
        g_total = Decimal(str(po.grand_total))
        total_expenses += g_total
        budget = pr_budget_map.get(po.purchase_request_id)
        if budget is None:
            pr_row = db.execute(
                select(PurchaseRequest.estimated_budget).where(
                    PurchaseRequest.id == po.purchase_request_id
                )
            ).scalar_one_or_none()
            budget = Decimal(str(pr_row)) if pr_row is not None else g_total
        total_savings += max(Decimal("0.00"), budget - g_total)

    pending_approvals = sum(
        1 for pr in prs if pr.status in {PRStatus.UNDER_REVIEW, PRStatus.AWAITING_HITL}
    )

    wf_stmt = (
        select(WorkflowRun, PurchaseRequest)
        .join(PurchaseRequest, WorkflowRun.purchase_request_id == PurchaseRequest.id)
        .where(WorkflowRun.status == WorkflowRunStatus.PAUSED_HITL)
    )
    if org_filter is not None:
        wf_stmt = wf_stmt.where(WorkflowRun.organization_id == org_filter)
    wf_rows = list(db.execute(wf_stmt.order_by(WorkflowRun.created_at.desc()).limit(10)).all())

    pending_queue: list[PendingHitlItemDTO] = []
    for wf, pr in wf_rows:
        draft_total = (wf.draft_po_payload or {}).get("grand_total")
        pending_queue.append(
            PendingHitlItemDTO(
                workflow_run_id=wf.id,
                purchase_request_id=pr.id,
                pr_number=pr.pr_number,
                pr_title=pr.title,
                estimated_budget=Decimal(str(pr.estimated_budget)),
                recommended_total=str(draft_total) if draft_total is not None else None,
                created_at=wf.created_at,
            )
        )

    ai_stmt = select(AIExecutionLog)
    if org_filter is not None:
        ai_stmt = ai_stmt.where(AIExecutionLog.organization_id == org_filter)
    ai_logs = list(db.execute(ai_stmt).scalars().all())

    ai_requests = len(ai_logs)
    token_consumption = sum(log.input_tokens + log.output_tokens for log in ai_logs)
    total_ai_cost = sum(
        (Decimal(str(log.estimated_cost_usd)) for log in ai_logs), Decimal("0.000000")
    )
    avg_latency = (
        round(sum(log.latency_ms for log in ai_logs) / ai_requests, 2) if ai_requests > 0 else 0.0
    )
    failed_ai = sum(1 for log in ai_logs if log.status != "success")
    injections_blocked = sum(1 for log in ai_logs if log.injection_flagged)

    return DashboardSummaryDTO(
        total_purchase_requests=len(prs),
        active_suppliers=active_suppliers,
        pending_approvals=pending_approvals,
        approved_purchase_orders=len(pos),
        total_procurement_expenses=total_expenses.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        estimated_savings=total_savings.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        ai_requests=ai_requests,
        token_consumption=token_consumption,
        estimated_ai_costs_usd=total_ai_cost.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP),
        average_processing_time_ms=avg_latency,
        failed_ai_requests=failed_ai,
        injection_attempts_blocked=injections_blocked,
        pr_status_breakdown=pr_breakdown,
        pending_hitl_queue=pending_queue,
    )
