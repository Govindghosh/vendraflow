from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_tenant,
    get_current_user,
    get_required_tenant,
    require_roles,
)
from app.core.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE_LIMIT
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.purchase_request import PRPriority, PRStatus
from app.models.user import User, UserRole
from app.schemas.purchase_request import (
    PRDTO,
    PRCreate,
    PRDetailDTO,
    PRTransitionRequest,
    PRUpdate,
)
from app.services.pr_service import (
    create_purchase_request,
    get_purchase_request_detail,
    list_purchase_requests,
    transition_purchase_request,
    update_draft_purchase_request,
)

router = APIRouter(prefix="/purchase-requests", tags=["Purchase Requests"])


@router.get("")
def get_purchase_requests(
    status_filter: PRStatus | None = Query(default=None, alias="status"),
    priority: PRPriority | None = Query(default=None),
    department: str | None = Query(default=None),
    q: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE_LIMIT),
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    items, total = list_purchase_requests(
        db,
        current_user=current_user,
        organization_id=tenant_id,
        allow_cross_tenant=allow_global,
        status=status_filter,
        priority=priority,
        department=department,
        q=q,
        page=page,
        page_size=page_size,
    )
    return {
        "data": [PRDTO.model_validate(pr).model_dump(mode="json") for pr in items],
        "meta": {
            "request_id": request_id_ctx.get(),
            "page": page,
            "page_size": page_size,
            "total": total,
        },
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def post_purchase_request(
    payload: PRCreate,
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
    pr = create_purchase_request(
        db, current_user=current_user, organization_id=organization_id, payload=payload
    )
    return {
        "data": PRDetailDTO.model_validate(pr).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.get("/{pr_id}")
def get_purchase_request(
    pr_id: UUID,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    pr = get_purchase_request_detail(
        db,
        current_user=current_user,
        organization_id=tenant_id,
        pr_id=pr_id,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": PRDetailDTO.model_validate(pr).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.patch("/{pr_id}")
def patch_purchase_request(
    pr_id: UUID,
    payload: PRUpdate,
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
    pr = update_draft_purchase_request(
        db,
        current_user=current_user,
        organization_id=organization_id,
        pr_id=pr_id,
        payload=payload,
    )
    return {
        "data": PRDetailDTO.model_validate(pr).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/{pr_id}/submit")
def post_submit_pr(
    pr_id: UUID,
    payload: PRTransitionRequest = PRTransitionRequest(),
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
    pr = transition_purchase_request(
        db,
        current_user=current_user,
        organization_id=organization_id,
        pr_id=pr_id,
        target_status=PRStatus.SUBMITTED,
        comment=payload.comment,
    )
    return {
        "data": PRDetailDTO.model_validate(pr).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/{pr_id}/review")
def post_review_pr(
    pr_id: UUID,
    payload: PRTransitionRequest = PRTransitionRequest(),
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
    pr = transition_purchase_request(
        db,
        current_user=current_user,
        organization_id=organization_id,
        pr_id=pr_id,
        target_status=PRStatus.UNDER_REVIEW,
        comment=payload.comment,
    )
    return {
        "data": PRDetailDTO.model_validate(pr).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/{pr_id}/approve")
def post_approve_pr(
    pr_id: UUID,
    payload: PRTransitionRequest = PRTransitionRequest(),
    current_user: User = Depends(
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.APPROVER)
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    pr = transition_purchase_request(
        db,
        current_user=current_user,
        organization_id=organization_id,
        pr_id=pr_id,
        target_status=PRStatus.APPROVED,
        comment=payload.comment,
    )
    return {
        "data": PRDetailDTO.model_validate(pr).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/{pr_id}/reject")
def post_reject_pr(
    pr_id: UUID,
    payload: PRTransitionRequest = PRTransitionRequest(),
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
    pr = transition_purchase_request(
        db,
        current_user=current_user,
        organization_id=organization_id,
        pr_id=pr_id,
        target_status=PRStatus.REJECTED,
        comment=payload.comment,
    )
    return {
        "data": PRDetailDTO.model_validate(pr).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
