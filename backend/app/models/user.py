from enum import StrEnum
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin


class UserRole(StrEnum):
    """Five enterprise RBAC roles required across VendraFlow."""

    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    PROCUREMENT_MANAGER = "procurement_manager"
    EMPLOYEE = "employee"
    APPROVER = "approver"


class User(Base, UUIDMixin, TimestampMixin):
    """Authenticated user bound to a tenant organization and RBAC role."""

    __tablename__ = "users"

    organization_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, name="user_role_enum", native_enum=False),
        nullable=False,
        index=True,
    )
    department: Mapped[str] = mapped_column(String(100), default="Procurement", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
