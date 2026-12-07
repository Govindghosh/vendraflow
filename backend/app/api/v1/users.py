from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_tenant, require_roles
from app.core.constants import ADMIN_USER_PAGE_SIZE, MAX_PAGE_SIZE_LIMIT
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.admin import UserCreate, UserDTO, UserUpdate
from app.services.org_user_service import create_user, list_users, update_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("")
def get_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=ADMIN_USER_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE_LIMIT),
    current_user: User = Depends(
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.PROCUREMENT_MANAGER)
    ),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    items, total = list_users(
        db, tenant_id=tenant_id, current_user=current_user, page=page, page_size=page_size
    )
    return {
        "data": [UserDTO.model_validate(u).model_dump(mode="json") for u in items],
        "meta": {
            "request_id": request_id_ctx.get(),
            "page": page,
            "page_size": page_size,
            "total": total,
        },
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def post_user(
    payload: UserCreate,
    current_user: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN)),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    user = create_user(db, current_user=current_user, tenant_id=tenant_id, payload=payload)
    return {
        "data": UserDTO.model_validate(user).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.patch("/{user_id}")
def patch_user(
    user_id: UUID,
    payload: UserUpdate,
    current_user: User = Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN)),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    user = update_user(
        db, current_user=current_user, tenant_id=tenant_id, user_id=user_id, payload=payload
    )
    return {
        "data": UserDTO.model_validate(user).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
