from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import bcrypt
from jose import JWTError, jwt

from app.core.config import get_settings
from app.core.constants import TOKEN_TYPE_ACCESS, TOKEN_TYPE_REFRESH
from app.core.exceptions import UnauthorizedError


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using bcrypt."""
    settings = get_settings()
    salt = bcrypt.gensalt(rounds=settings.BCRYPT_ROUNDS)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plain-text password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def _get_signing_key(token_type: str) -> str:
    """Return distinct HMAC secrets for access vs refresh tokens."""
    settings = get_settings()
    if token_type == TOKEN_TYPE_REFRESH:
        return settings.effective_jwt_refresh_secret
    return settings.effective_jwt_secret


def _create_token(
    *,
    subject: UUID,
    organization_id: UUID,
    role: str,
    token_type: str,
    expires_delta: timedelta,
) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "jti": str(uuid4()),
        "sub": str(subject),
        "organization_id": str(organization_id),
        "role": role,
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
    }
    return jwt.encode(payload, _get_signing_key(token_type), algorithm=settings.JWT_ALGORITHM)


def create_access_token(user_id: UUID, organization_id: UUID, role: str) -> str:
    settings = get_settings()
    return _create_token(
        subject=user_id,
        organization_id=organization_id,
        role=role,
        token_type=TOKEN_TYPE_ACCESS,
        expires_delta=settings.access_token_ttl,
    )


def create_refresh_token(user_id: UUID, organization_id: UUID, role: str) -> str:
    settings = get_settings()
    return _create_token(
        subject=user_id,
        organization_id=organization_id,
        role=role,
        token_type=TOKEN_TYPE_REFRESH,
        expires_delta=settings.refresh_token_ttl,
    )


def decode_token(token: str, expected_type: str = TOKEN_TYPE_ACCESS) -> dict[str, Any]:
    """Decode and validate JWT claims using the expected token type's signing secret."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            _get_signing_key(expected_type),
            algorithms=[settings.JWT_ALGORITHM],
        )
    except JWTError as exc:
        raise UnauthorizedError("Invalid or expired authentication token.") from exc

    if payload.get("type") != expected_type:
        raise UnauthorizedError("Invalid token type.")
    if not payload.get("sub") or not payload.get("organization_id") or not payload.get("role"):
        raise UnauthorizedError("Malformed authentication token claims.")
    return payload
