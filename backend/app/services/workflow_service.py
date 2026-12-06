from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.ai.graph import STAGE_ORDER, execute_procurement_graph
from app.ai.tool_guard import ToolExecutionContext
from app.core.exceptions import AppError, NotFoundError, StateTransitionError
from app.db.session import SessionLocal
from app.models.purchase_request import PRStatus
from app.models.user import User, UserRole
from app.models.workflow import (
    WorkflowRun,
    WorkflowRunStatus,
    WorkflowStep,
    WorkflowStepStatus,
    utcnow,
)
from app.repositories.pr_repo import PurchaseRequestRepository
from app.repositories.quotation_repo import QuotationRepository
from app.repositories.workflow_repo import WorkflowRepository
from app.schemas.workflow import ScoringWeightsInput, WorkflowRunRequest
from app.services.pricing_engine import ScoringWeightsConfig, score_and_rank_quotations


async def create_and_start_workflow(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    payload: WorkflowRunRequest,
) -> WorkflowRun:
    requester_filter = current_user.id if current_user.role == UserRole.EMPLOYEE else None
    pr = PurchaseRequestRepository(db).get_detail_by_id(
        organization_id, payload.purchase_request_id, requester_id=requester_filter
    )
    if pr is None:
        raise NotFoundError("Purchase request not found.")

    quotes = QuotationRepository(db).list_by_pr(organization_id, pr.id)
    if not quotes:
        raise AppError(
            "VALIDATION_ERROR",
            "At least one supplier quotation must be uploaded before starting an AI workflow.",
            status_code=422,
        )

    if payload.simulate_fail_stage and payload.simulate_fail_stage not in STAGE_ORDER:
        raise AppError("VALIDATION_ERROR", "Invalid simulate_fail_stage name.", status_code=422)

    run = WorkflowRun(
        organization_id=organization_id,
        purchase_request_id=pr.id,
        thread_id=f"vf-{uuid4()}",
        initiated_by=current_user.id,
        status=WorkflowRunStatus.RUNNING,
        current_stage="document_extraction",
        weights_config=payload.weights.model_dump(mode="json"),
        simulate_fail_stage=payload.simulate_fail_stage,
        started_at=utcnow(),
    )
    db.add(run)
    db.flush()

    for stage_name, order in STAGE_ORDER.items():
        db.add(
            WorkflowStep(
                organization_id=organization_id,
                workflow_run_id=run.id,
                stage_name=stage_name,
                stage_order=order,
                status=WorkflowStepStatus.PENDING,
                attempt_count=0,
            )
        )

    if pr.status in {PRStatus.SUBMITTED, PRStatus.UNDER_REVIEW}:
        pr.status = PRStatus.AI_PROCESSING

    db.commit()
    db.refresh(run)

    if payload.execute_sync:
        ctx = ToolExecutionContext(
            user_id=current_user.id,
            organization_id=organization_id,
            user_role=current_user.role,
            workflow_run_id=run.id,
        )
        await execute_procurement_graph(db, run=run, ctx=ctx)

    return WorkflowRepository(db).get_detail(organization_id, run.id)  # type: ignore[return-value]


async def run_workflow_in_background(
    *,
    workflow_run_id: UUID,
    organization_id: UUID,
    user_id: UUID,
    user_role: UserRole,
) -> None:
    """Execute workflow asynchronously using an isolated DB session."""
    db = SessionLocal()
    try:
        run = WorkflowRepository(db).get_detail(organization_id, workflow_run_id)
        if run is None:
            return
        ctx = ToolExecutionContext(
            user_id=user_id,
            organization_id=organization_id,
            user_role=user_role,
            workflow_run_id=run.id,
        )
        await execute_procurement_graph(db, run=run, ctx=ctx)
    finally:
        db.close()


async def resume_failed_workflow(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    workflow_run_id: UUID,
    execute_sync: bool = True,
) -> WorkflowRun:
    run = WorkflowRepository(db).get_detail(organization_id, workflow_run_id)
    if run is None:
        raise NotFoundError("Workflow run not found.")
    if run.status != WorkflowRunStatus.FAILED:
        raise StateTransitionError(
            "Only failed workflows can be resumed from a failed stage "
            f"(current: {run.status.value})."
        )

    run.status = WorkflowRunStatus.RUNNING
    run.error_message = None
    run.simulate_fail_stage = None
    db.commit()

    if execute_sync:
        ctx = ToolExecutionContext(
            user_id=current_user.id,
            organization_id=organization_id,
            user_role=current_user.role,
            workflow_run_id=run.id,
        )
        await execute_procurement_graph(db, run=run, ctx=ctx)

    return WorkflowRepository(db).get_detail(organization_id, run.id)  # type: ignore[return-value]


def recalculate_workflow_weights(
    db: Session,
    *,
    organization_id: UUID,
    workflow_run_id: UUID,
    new_weights: ScoringWeightsInput,
) -> WorkflowRun:
    run = WorkflowRepository(db).get_detail(organization_id, workflow_run_id)
    if run is None:
        raise NotFoundError("Workflow run not found.")

    rec = dict(run.final_recommendation_json or {})
    ranked = rec.get("ranked_quotations") or []
    if not ranked:
        raise StateTransitionError("No ranked quotations available yet to recalculate.")

    weights_cfg = ScoringWeightsConfig.model_validate(new_weights.model_dump())
    re_ranked = score_and_rank_quotations(ranked, weights=weights_cfg)
    winner = re_ranked[0]
    rec["ranked_quotations"] = re_ranked
    rec["recommended_quotation_id"] = winner["quotation_id"]
    rec["recommended_supplier_id"] = winner["supplier_id"]
    rec["rationale"] = (
        f"Recommended supplier: {winner['supplier_name']} (Rank #1, deterministic score "
        f"{winner['weighted_score']}/100, grand total ${winner['grand_total']}, "
        f"lead time {winner['delivery_lead_days']} days, terms {winner['payment_terms']})."
    )
    run.weights_config = new_weights.model_dump(mode="json")
    run.final_recommendation_json = rec
    db.commit()
    return WorkflowRepository(db).get_detail(organization_id, run.id)  # type: ignore[return-value]
