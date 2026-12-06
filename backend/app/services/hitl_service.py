from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError, StateTransitionError
from app.models.purchase_order import HITLDecision, HITLReview
from app.models.purchase_request import PRStatus, PRStatusHistory
from app.models.quotation import ExtractionStatus, QuotationLineItem
from app.models.user import User, UserRole
from app.models.workflow import WorkflowRunStatus, WorkflowStep, WorkflowStepStatus
from app.repositories.pr_repo import PurchaseRequestRepository
from app.repositories.quotation_repo import QuotationRepository
from app.repositories.supplier_repo import SupplierRepository
from app.repositories.workflow_repo import WorkflowRepository
from app.schemas.extraction import ExtractedQuotationSchema
from app.schemas.hitl_po import HITLDecisionRequest, QuotationCorrectionsPayload
from app.services.po_service import finalize_purchase_order
from app.services.pricing_engine import (
    ScoringWeightsConfig,
    compute_quotation_financials,
    score_and_rank_quotations,
)

FINAL_DECISION_ROLES = {UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.APPROVER}


def _apply_quotation_corrections(
    db: Session,
    *,
    organization_id: UUID,
    quotation_id: UUID,
    pr_budget: Decimal,
    corrections: QuotationCorrectionsPayload,
) -> dict[str, Any]:
    quotation = QuotationRepository(db).get_with_lines(organization_id, quotation_id)
    if quotation is None:
        raise NotFoundError("Target quotation for correction not found.")

    payload = dict(quotation.extracted_payload or {})
    if corrections.delivery_lead_days is not None:
        payload["delivery_lead_days"] = corrections.delivery_lead_days
    if corrections.payment_terms is not None:
        payload["payment_terms"] = corrections.payment_terms
    if corrections.shipping_cost is not None:
        payload["shipping_cost"] = str(corrections.shipping_cost)
    if corrections.discount_amount is not None:
        payload["discount_amount"] = str(corrections.discount_amount)

    line_items_payload = list(payload.get("line_items") or [])
    db_lines = list(quotation.line_items)

    for upd in corrections.line_updates:
        matched_idx: int | None = None
        if upd.line_item_id is not None:
            for idx, dl in enumerate(db_lines):
                if dl.id == upd.line_item_id:
                    matched_idx = idx
                    break
        elif upd.product_name:
            for idx, dl in enumerate(db_lines):
                if dl.product_name.lower() == upd.product_name.lower():
                    matched_idx = idx
                    break
        if matched_idx is None and db_lines:
            matched_idx = 0

        if matched_idx is not None and matched_idx < len(line_items_payload):
            target = dict(line_items_payload[matched_idx])
            if upd.product_name is not None:
                target["product_name"] = upd.product_name
            if upd.quantity is not None:
                target["quantity"] = str(upd.quantity)
            if upd.unit_price is not None:
                target["unit_price"] = str(upd.unit_price)
            if upd.tax_rate_percent is not None:
                target["tax_rate_percent"] = str(upd.tax_rate_percent)
            line_items_payload[matched_idx] = target

    payload["line_items"] = line_items_payload
    extracted = ExtractedQuotationSchema.model_validate(payload)
    totals = compute_quotation_financials(extracted, pr_estimated_budget=pr_budget)

    quotation.extracted_payload = extracted.model_dump(mode="json")
    quotation.deterministic_totals = totals
    quotation.extraction_status = ExtractionStatus.CORRECTED

    quotation.line_items.clear()
    db.flush()
    for line in totals["line_breakdowns"]:
        quotation.line_items.append(
            QuotationLineItem(
                organization_id=organization_id,
                quotation_id=quotation.id,
                product_name=line["product_name"],
                quantity=Decimal(line["quantity"]),
                unit_price=Decimal(line["unit_price"]),
                tax_rate_percent=Decimal(line["tax_rate_percent"]),
                line_total=Decimal(line["line_total"]),
                tax_amount=Decimal(line["tax_amount"]),
                availability_status=line["availability_status"],
            )
        )
    db.flush()
    return totals


def _refresh_workflow_ranking_from_quotes(
    db: Session,
    *,
    organization_id: UUID,
    run: Any,
    pr_budget: Decimal,
) -> None:
    quotes = QuotationRepository(db).list_by_pr(organization_id, run.purchase_request_id)
    sup_repo = SupplierRepository(db)
    sup_map = {
        str(s.id): s
        for s in sup_repo.get_many_by_ids(organization_id, [q.supplier_id for q in quotes])
    }

    candidates: list[dict[str, Any]] = []
    for q in quotes:
        payload = q.extracted_payload or {}
        totals = q.deterministic_totals or {}
        sup = sup_map.get(str(q.supplier_id))
        candidates.append(
            {
                "quotation_id": str(q.id),
                "supplier_id": str(q.supplier_id),
                "supplier_name": sup.name if sup else "Authorized Supplier",
                "file_name": q.file_name,
                "grand_total": totals.get("grand_total", "0.00"),
                "subtotal": totals.get("subtotal", "0.00"),
                "total_tax": totals.get("total_tax", "0.00"),
                "variance_vs_budget": totals.get("variance_vs_budget"),
                "estimated_savings": totals.get("estimated_savings"),
                "delivery_lead_days": payload.get("delivery_lead_days")
                or (sup.default_lead_time_days if sup else 14),
                "payment_terms": payload.get("payment_terms")
                or (sup.payment_terms if sup else "Net 30"),
                "line_items": totals.get("line_breakdowns", []),
                "delivery_performance_score": str(sup.delivery_performance_score)
                if sup
                else "85.00",
                "quality_rating": str(sup.quality_rating) if sup else "4.00",
                "risk_level": sup.risk_level.value if sup else "low",
                "prompt_injection_detected": q.prompt_injection_detected,
            }
        )

    weights = ScoringWeightsConfig.model_validate(run.weights_config or {})
    ranked = score_and_rank_quotations(candidates, weights=weights)
    if ranked:
        winner = ranked[0]
        rec = dict(run.final_recommendation_json or {})
        rec["ranked_quotations"] = ranked
        rec["recommended_quotation_id"] = winner["quotation_id"]
        rec["recommended_supplier_id"] = winner["supplier_id"]
        rec["rationale"] = (
            f"Recommended supplier: {winner['supplier_name']} (Rank #1, deterministic score "
            f"{winner['weighted_score']}/100, grand total ${winner['grand_total']}, "
            f"lead time {winner['delivery_lead_days']} days, terms {winner['payment_terms']})."
        )
        run.final_recommendation_json = rec


def submit_hitl_decision(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    workflow_run_id: UUID,
    payload: HITLDecisionRequest,
) -> tuple[WorkflowRunStatus, HITLReview, Any]:
    run = WorkflowRepository(db).get_detail(organization_id, workflow_run_id)
    if run is None:
        raise NotFoundError("Workflow run not found.")
    if run.status != WorkflowRunStatus.PAUSED_HITL:
        raise StateTransitionError(
            "Workflow must be in 'paused_hitl' state for HITL review "
            f"(current: {run.status.value})."
        )

    if current_user.role == UserRole.EMPLOYEE:
        raise ForbiddenError("Employees are not authorized to submit HITL decisions.")

    will_finalize = payload.decision == "approved" or (
        payload.decision == "corrected" and payload.approve_after_correction
    )
    if (will_finalize or payload.decision == "rejected") and (
        current_user.role not in FINAL_DECISION_ROLES
    ):
        raise ForbiddenError(
            "Only Approver, Org Admin, or Super Admin may approve or reject "
            "final PO recommendations."
        )

    pr = PurchaseRequestRepository(db).get_detail_by_id(organization_id, run.purchase_request_id)
    if pr is None:
        raise NotFoundError("Purchase request not found.")

    rec = run.final_recommendation_json or {}
    target_q_id = payload.selected_quotation_id
    if target_q_id is None and rec.get("recommended_quotation_id"):
        target_q_id = UUID(str(rec["recommended_quotation_id"]))

    if payload.corrections is not None and target_q_id is not None:
        _apply_quotation_corrections(
            db,
            organization_id=organization_id,
            quotation_id=target_q_id,
            pr_budget=Decimal(str(pr.estimated_budget)),
            corrections=payload.corrections,
        )
        _refresh_workflow_ranking_from_quotes(
            db,
            organization_id=organization_id,
            run=run,
            pr_budget=Decimal(str(pr.estimated_budget)),
        )

    decision_enum = (
        HITLDecision.APPROVED
        if payload.decision == "approved"
        else HITLDecision.REJECTED
        if payload.decision == "rejected"
        else HITLDecision.CORRECTED
    )
    review = HITLReview(
        organization_id=organization_id,
        workflow_run_id=run.id,
        reviewer_id=current_user.id,
        decision=decision_enum,
        selected_quotation_id=target_q_id,
        corrections_json=payload.corrections.model_dump(mode="json")
        if payload.corrections
        else {},
        comments=payload.comments.strip(),
    )
    db.add(review)
    db.flush()

    if payload.decision == "rejected":
        now = datetime.now(UTC)
        run.status = WorkflowRunStatus.REJECTED
        run.current_stage = "rejected"
        run.completed_at = now
        prev_status = pr.status
        pr.status = PRStatus.REJECTED
        pr.reviewer_id = current_user.id
        pr.rejection_reason = payload.comments.strip() or "Rejected at HITL review gate."
        db.add(
            PRStatusHistory(
                organization_id=organization_id,
                purchase_request_id=pr.id,
                from_status=prev_status.value,
                to_status=PRStatus.REJECTED.value,
                changed_by=current_user.id,
                comment=pr.rejection_reason,
            )
        )
        hitl_step = db.execute(
            select(WorkflowStep).where(
                WorkflowStep.workflow_run_id == run.id,
                WorkflowStep.stage_name == "hitl_approval",
            )
        ).scalar_one_or_none()
        if hitl_step is not None:
            hitl_step.status = WorkflowStepStatus.COMPLETED
            hitl_step.output_json = {"decision": "rejected", "comments": pr.rejection_reason}
            hitl_step.completed_at = now
        db.commit()
        db.refresh(review)
        return WorkflowRunStatus.REJECTED, review, None

    if will_finalize:
        db.commit()
        db.refresh(review)
        po = finalize_purchase_order(
            db,
            organization_id=organization_id,
            approver=current_user,
            workflow_run_id=run.id,
            selected_quotation_id=target_q_id,
            hitl_review=review,
        )
        return WorkflowRunStatus.COMPLETED, review, po

    db.commit()
    db.refresh(review)
    return WorkflowRunStatus.PAUSED_HITL, review, None
