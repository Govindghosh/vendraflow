from datetime import UTC, date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.db.base import Base, TenantScopedMixin, TimestampMixin, UUIDMixin

JSONType = JSON().with_variant(JSONB(), "postgresql")


class PRStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    AI_PROCESSING = "ai_processing"
    AWAITING_HITL = "awaiting_hitl"
    APPROVED = "approved"
    REJECTED = "rejected"
    PO_ISSUED = "po_issued"


class PRPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PurchaseRequest(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Tenant-scoped purchase request with lifecycle state tracking."""

    __tablename__ = "purchase_requests"
    __table_args__ = (
        UniqueConstraint("organization_id", "pr_number", name="uq_pr_org_number"),
    )

    pr_number: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    requester_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    priority: Mapped[PRPriority] = mapped_column(
        SAEnum(PRPriority, name="pr_priority_enum", native_enum=False),
        default=PRPriority.MEDIUM,
        nullable=False,
        index=True,
    )
    estimated_budget: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    expected_delivery_date: Mapped[date] = mapped_column(Date, nullable=False)
    justification: Mapped[str] = mapped_column(Text, default="", nullable=False)
    supporting_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    supporting_docs: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, default=list, nullable=False
    )
    status: Mapped[PRStatus] = mapped_column(
        SAEnum(PRStatus, name="pr_status_enum", native_enum=False),
        default=PRStatus.DRAFT,
        nullable=False,
        index=True,
    )
    reviewer_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    line_items: Mapped[list["PRLineItem"]] = relationship(
        back_populates="purchase_request",
        cascade="all, delete-orphan",
        order_by="PRLineItem.created_at",
    )
    status_history: Mapped[list["PRStatusHistory"]] = relationship(
        back_populates="purchase_request",
        cascade="all, delete-orphan",
        order_by="PRStatusHistory.created_at",
    )


class PRLineItem(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Individual requested line item belonging to a PurchaseRequest."""

    __tablename__ = "pr_line_items"

    purchase_request_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("purchase_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_name: Mapped[str] = mapped_column(String(200), nullable=False)
    sku_or_spec: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
    unit: Mapped[str] = mapped_column(String(32), default="units", nullable=False)
    target_unit_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    purchase_request: Mapped[PurchaseRequest] = relationship(back_populates="line_items")


class PRStatusHistory(Base, UUIDMixin, TenantScopedMixin):
    """Audit trail entry for every PurchaseRequest lifecycle transition."""

    __tablename__ = "pr_status_history"

    purchase_request_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("purchase_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    from_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    to_status: Mapped[str] = mapped_column(String(32), nullable=False)
    changed_by: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    comment: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    purchase_request: Mapped[PurchaseRequest] = relationship(back_populates="status_history")
