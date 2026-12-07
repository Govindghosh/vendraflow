from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.constants import TOKEN_TYPE_REFRESH
from app.core.exceptions import UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.models.organization import Organization
from app.models.user import User
from app.schemas.auth import TokenPayloadDTO, UserProfileDTO


def build_user_profile(db: Session, user: User) -> UserProfileDTO:
    org = db.execute(
        select(Organization).where(Organization.id == user.organization_id)
    ).scalar_one()
    return UserProfileDTO(
        id=user.id,
        organization_id=user.organization_id,
        organization_name=org.name,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        department=user.department,
        is_active=user.is_active,
        created_at=user.created_at,
    )


def _issue_token_payload(db: Session, user: User) -> TokenPayloadDTO:
    settings = get_settings()
    return TokenPayloadDTO(
        access_token=create_access_token(user.id, user.organization_id, user.role.value),
        refresh_token=create_refresh_token(user.id, user.organization_id, user.role.value),
        expires_in=int(settings.access_token_ttl.total_seconds()),
        user=build_user_profile(db, user),
    )


def authenticate_user(db: Session, email: str, password: str) -> TokenPayloadDTO:
    normalized_email = email.strip().lower()
    user = db.execute(select(User).where(User.email == normalized_email)).scalar_one_or_none()
    if user is None or not verify_password(password, user.password_hash):
        raise UnauthorizedError("Invalid email or password.")
    if not user.is_active:
        raise UnauthorizedError("User account is disabled.")

    org = db.execute(
        select(Organization).where(Organization.id == user.organization_id)
    ).scalar_one_or_none()
    if org is None or not org.is_active:
        raise UnauthorizedError("Organization account is disabled.")

    return _issue_token_payload(db, user)


def refresh_user_tokens(db: Session, refresh_token: str) -> TokenPayloadDTO:
    claims = decode_token(refresh_token, expected_type=TOKEN_TYPE_REFRESH)
    try:
        user_id = UUID(str(claims["sub"]))
    except ValueError as exc:
        raise UnauthorizedError("Invalid subject identifier in refresh token.") from exc

    user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if user is None or not user.is_active:
        raise UnauthorizedError("User account is inactive or does not exist.")

    org = db.execute(
        select(Organization).where(Organization.id == user.organization_id)
    ).scalar_one_or_none()
    if org is None or not org.is_active:
        raise UnauthorizedError("Organization account is disabled.")

    return _issue_token_payload(db, user)
