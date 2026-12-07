from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_tenant,
    get_current_user,
    get_required_tenant,
    require_roles,
)
from app.core.constants import MAX_PAGE_SIZE_LIMIT, PO_AND_WORKFLOW_PAGE_SIZE
from app.core.exceptions import NotFoundError
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.user import User, UserRole
from app.repositories.workflow_repo import WorkflowRepository
from app.schemas.hitl_po import (
    HITLDecisionRequest,
    HITLDecisionResponseDTO,
    HITLReviewDTO,
    PurchaseOrderDTO,
)
from app.schemas.workflow import (
    ScoringWeightsInput,
    WorkflowRunDetailDTO,
    WorkflowRunDTO,
    WorkflowRunRequest,
)
from app.services.hitl_service import submit_hitl_decision
from app.services.workflow_service import (
    create_and_start_workflow,
    recalculate_workflow_weights,
    resume_failed_workflow,
    run_workflow_in_background,
)

router = APIRouter(prefix="/workflows", tags=["AI Workflows"])


@router.get("")
def get_workflows(
    purchase_request_id: UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=PO_AND_WORKFLOW_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE_LIMIT),
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    items, total = WorkflowRepository(db).list_runs(
        tenant_id,
        purchase_request_id=purchase_request_id,
        status=status_filter,
        page=page,
        page_size=page_size,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": [WorkflowRunDTO.model_validate(r).model_dump(mode="json") for r in items],
        "meta": {
            "request_id": request_id_ctx.get(),
            "page": page,
            "page_size": page_size,
            "total": total,
        },
    }


@router.post("/run", status_code=status.HTTP_202_ACCEPTED)
async def post_run_workflow(
    payload: WorkflowRunRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.PROCUREMENT_MANAGER,
            UserRole.EMPLOYEE,
        )
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    run = await create_and_start_workflow(
        db, current_user=current_user, organization_id=organization_id, payload=payload
    )
    if not payload.execute_sync:
        background_tasks.add_task(
            run_workflow_in_background,
            workflow_run_id=run.id,
            organization_id=organization_id,
            user_id=current_user.id,
            user_role=current_user.role,
        )
    return {
        "data": WorkflowRunDetailDTO.model_validate(run).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.get("/{workflow_id}")
def get_workflow_detail(
    workflow_id: UUID,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    run = WorkflowRepository(db).get_detail(
        tenant_id, workflow_id, allow_cross_tenant=allow_global
    )
    if run is None:
        raise NotFoundError("Workflow run not found.")
    return {
        "data": WorkflowRunDetailDTO.model_validate(run).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/{workflow_id}/resume")
async def post_resume_workflow(
    workflow_id: UUID,
    current_user: User = Depends(
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.PROCUREMENT_MANAGER,
            UserRole.APPROVER,
        )
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    run = await resume_failed_workflow(
        db,
        current_user=current_user,
        organization_id=organization_id,
        workflow_run_id=workflow_id,
        execute_sync=True,
    )
    return {
        "data": WorkflowRunDetailDTO.model_validate(run).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/{workflow_id}/recalculate")
def post_recalculate_weights(
    workflow_id: UUID,
    payload: ScoringWeightsInput,
    _: User = Depends(
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.PROCUREMENT_MANAGER,
            UserRole.APPROVER,
        )
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    run = recalculate_workflow_weights(
        db,
        organization_id=organization_id,
        workflow_run_id=workflow_id,
        new_weights=payload,
    )
    return {
        "data": WorkflowRunDetailDTO.model_validate(run).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/{workflow_id}/hitl-decision")
def post_hitl_decision(
    workflow_id: UUID,
    payload: HITLDecisionRequest,
    current_user: User = Depends(
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.PROCUREMENT_MANAGER,
            UserRole.APPROVER,
        )
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    wf_status, review, po = submit_hitl_decision(
        db,
        current_user=current_user,
        organization_id=organization_id,
        workflow_run_id=workflow_id,
        payload=payload,
    )
    dto = HITLDecisionResponseDTO(
        workflow_status=wf_status.value,
        review=HITLReviewDTO.model_validate(review),
        purchase_order=PurchaseOrderDTO.model_validate(po) if po is not None else None,
    )
    return {
        "data": dto.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
