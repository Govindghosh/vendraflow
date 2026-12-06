from decimal import Decimal
from enum import StrEnum
from typing import Any

from sqlalchemy import Boolean, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.db.base import Base, TenantScopedMixin, TimestampMixin, UUIDMixin

JSONType = JSON().with_variant(JSONB(), "postgresql")


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Supplier(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Tenant-scoped supplier profile, catalog, performance metrics, and payment terms."""

    __tablename__ = "suppliers"
    __table_args__ = (
        UniqueConstraint("organization_id", "code", name="uq_suppliers_org_code"),
    )

    name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    contact_name: Mapped[str] = mapped_column(String(140), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(40), default="", nullable=False)
    categories: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    supplied_products: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, default=list, nullable=False
    )
    payment_terms: Mapped[str] = mapped_column(String(64), default="Net 30", nullable=False)
    default_lead_time_days: Mapped[int] = mapped_column(Integer, default=14, nullable=False)
    delivery_performance_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=Decimal("90.00"), nullable=False
    )
    quality_rating: Mapped[Decimal] = mapped_column(
        Numeric(3, 2), default=Decimal("4.20"), nullable=False
    )
    risk_level: Mapped[RiskLevel] = mapped_column(
        SAEnum(RiskLevel, name="supplier_risk_enum", native_enum=False),
        default=RiskLevel.LOW,
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
