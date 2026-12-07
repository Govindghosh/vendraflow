from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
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
from app.models.purchase_order import POStatus
from app.models.user import User, UserRole
from app.schemas.hitl_po import PurchaseOrderDTO, PurchaseOrderFinalizeRequest
from app.services.po_service import PurchaseOrderRepository, finalize_purchase_order

router = APIRouter(prefix="/purchase-orders", tags=["Purchase Orders"])


@router.get("")
def get_purchase_orders(
    status_filter: POStatus | None = Query(default=None, alias="status"),
    supplier_id: UUID | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=PO_AND_WORKFLOW_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE_LIMIT),
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    items, total = PurchaseOrderRepository(db).list_orders(
        tenant_id,
        status=status_filter,
        supplier_id=supplier_id,
        page=page,
        page_size=page_size,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": [PurchaseOrderDTO.model_validate(po).model_dump(mode="json") for po in items],
        "meta": {
            "request_id": request_id_ctx.get(),
            "page": page,
            "page_size": page_size,
            "total": total,
        },
    }


@router.get("/{po_id}")
def get_purchase_order(
    po_id: UUID,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    po = PurchaseOrderRepository(db).get_detail(
        tenant_id, po_id, allow_cross_tenant=allow_global
    )
    if po is None:
        raise NotFoundError("Purchase Order not found.")
    return {
        "data": PurchaseOrderDTO.model_validate(po).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/finalize", status_code=status.HTTP_201_CREATED)
def post_finalize_purchase_order(
    payload: PurchaseOrderFinalizeRequest,
    current_user: User = Depends(
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.APPROVER)
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    po = finalize_purchase_order(
        db,
        organization_id=organization_id,
        approver=current_user,
        workflow_run_id=payload.workflow_run_id,
        selected_quotation_id=payload.selected_quotation_id,
    )
    return {
        "data": PurchaseOrderDTO.model_validate(po).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
