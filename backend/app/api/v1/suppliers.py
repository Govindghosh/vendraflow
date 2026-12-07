from decimal import Decimal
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
from app.models.supplier import RiskLevel
from app.models.user import User, UserRole
from app.schemas.supplier import (
    SupplierCompareRequest,
    SupplierCreate,
    SupplierDTO,
    SupplierUpdate,
)
from app.services.supplier_service import (
    compare_suppliers_profiles,
    create_supplier,
    get_supplier_detail,
    list_suppliers,
    update_supplier,
)

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])


@router.get("")
def get_suppliers(
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    min_rating: Decimal | None = Query(default=None, ge=0, le=5),
    payment_terms: str | None = Query(default=None),
    risk_level: RiskLevel | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE_LIMIT),
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    items, total = list_suppliers(
        db,
        organization_id=tenant_id,
        allow_cross_tenant=allow_global,
        q=q,
        category=category,
        min_rating=min_rating,
        payment_terms=payment_terms,
        risk_level=risk_level,
        is_active=is_active,
        page=page,
        page_size=page_size,
    )
    return {
        "data": [SupplierDTO.model_validate(s).model_dump(mode="json") for s in items],
        "meta": {
            "request_id": request_id_ctx.get(),
            "page": page,
            "page_size": page_size,
            "total": total,
        },
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def post_supplier(
    payload: SupplierCreate,
    _: User = Depends(
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.PROCUREMENT_MANAGER)
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    supplier = create_supplier(db, organization_id=organization_id, payload=payload)
    return {
        "data": SupplierDTO.model_validate(supplier).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/compare")
def post_compare_suppliers(
    payload: SupplierCompareRequest,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    comparison = compare_suppliers_profiles(
        db,
        organization_id=tenant_id,
        supplier_ids=payload.supplier_ids,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": comparison.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.get("/{supplier_id}")
def get_supplier(
    supplier_id: UUID,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    detail = get_supplier_detail(
        db,
        organization_id=tenant_id,
        supplier_id=supplier_id,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": detail.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.patch("/{supplier_id}")
def patch_supplier(
    supplier_id: UUID,
    payload: SupplierUpdate,
    _: User = Depends(
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.PROCUREMENT_MANAGER)
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    supplier = update_supplier(
        db, organization_id=organization_id, supplier_id=supplier_id, payload=payload
    )
    return {
        "data": SupplierDTO.model_validate(supplier).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
