from collections.abc import Callable
from uuid import UUID

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import ORG_HEADER_NAME, TOKEN_TYPE_ACCESS
from app.core.exceptions import ForbiddenError, TenantIsolationError, UnauthorizedError
from app.core.security import decode_token
from app.db.session import get_db
from app.models.organization import Organization
from app.models.user import User, UserRole

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve authenticated, active User from verified Bearer JWT."""
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Bearer authentication token is required.")

    claims = decode_token(credentials.credentials, expected_type=TOKEN_TYPE_ACCESS)
    try:
        user_id = UUID(str(claims["sub"]))
    except ValueError as exc:
        raise UnauthorizedError("Invalid subject identifier in token.") from exc

    user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if user is None or not user.is_active:
        raise UnauthorizedError("User account is inactive or does not exist.")

    org = db.execute(
        select(Organization).where(Organization.id == user.organization_id)
    ).scalar_one_or_none()
    if org is None or not org.is_active:
        raise UnauthorizedError("Organization is inactive or does not exist.")

    return user


def get_current_tenant(
    current_user: User = Depends(get_current_user),
    x_organization_id: str | None = Header(default=None, alias=ORG_HEADER_NAME),
) -> UUID | None:
    """Derive strict tenant context from JWT; allow X-Organization-Id only for Super Admin."""
    if current_user.role == UserRole.SUPER_ADMIN:
        if x_organization_id:
            try:
                return UUID(x_organization_id)
            except ValueError as exc:
                raise TenantIsolationError("Invalid X-Organization-Id header.") from exc
        return None

    if x_organization_id:
        try:
            header_org = UUID(x_organization_id)
        except ValueError as exc:
            raise TenantIsolationError("Invalid X-Organization-Id header.") from exc
        if header_org != current_user.organization_id:
            raise TenantIsolationError(
                "Non-Super Admin users cannot override organization scope."
            )

    return current_user.organization_id


def get_required_tenant(
    tenant_id: UUID | None = Depends(get_current_tenant),
    current_user: User = Depends(get_current_user),
) -> UUID:
    """Require concrete organization_id (for writes, defaults Super Admin to own org if unset)."""
    if tenant_id is not None:
        return tenant_id
    return current_user.organization_id


def require_roles(*allowed_roles: UserRole) -> Callable[[User], User]:
    """Enforce API-level RBAC against verified User.role."""

    def _guard(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenError(
                f"Role '{current_user.role.value}' is not authorized for this operation."
            )
        return current_user

    return _guard
