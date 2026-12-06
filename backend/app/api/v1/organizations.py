from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.admin import OrganizationCreate, OrganizationDTO, OrganizationUpdate
from app.services.org_user_service import (
    create_organization,
    list_organizations,
    update_organization,
)

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("")
def get_organizations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    orgs = list_organizations(db, current_user)
    return {
        "data": [OrganizationDTO.model_validate(o).model_dump(mode="json") for o in orgs],
        "meta": {"request_id": request_id_ctx.get(), "total": len(orgs)},
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def post_organization(
    payload: OrganizationCreate,
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    org = create_organization(db, payload)
    return {
        "data": OrganizationDTO.model_validate(org).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.patch("/{org_id}")
def patch_organization(
    org_id: UUID,
    payload: OrganizationUpdate,
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    org = update_organization(db, org_id, payload)
    return {
        "data": OrganizationDTO.model_validate(org).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
