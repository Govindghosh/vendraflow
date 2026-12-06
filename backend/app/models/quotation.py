from decimal import Decimal
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.db.base import Base, TenantScopedMixin, TimestampMixin, UUIDMixin

JSONType = JSON().with_variant(JSONB(), "postgresql")


class ExtractionStatus(StrEnum):
    PENDING = "pending"
    EXTRACTED = "extracted"
    FAILED = "failed"
    CORRECTED = "corrected"


class PRSupportingAttachment(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Uploaded supporting document attached to a PurchaseRequest (PDF, TXT, MD)."""

    __tablename__ = "pr_supporting_attachments"

    purchase_request_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("purchase_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    uploaded_by: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(16), nullable=False)
    file_hash_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    extracted_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    char_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class SupplierQuotation(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Supplier quotation document with strict schema extraction and security flags."""

    __tablename__ = "supplier_quotations"

    purchase_request_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("purchase_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    supplier_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("suppliers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    uploaded_by: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(16), nullable=False)
    file_hash_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    raw_text_length: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extraction_status: Mapped[ExtractionStatus] = mapped_column(
        SAEnum(ExtractionStatus, name="extraction_status_enum", native_enum=False),
        default=ExtractionStatus.PENDING,
        nullable=False,
    )
    extracted_payload: Mapped[dict[str, Any]] = mapped_column(
        JSONType, default=dict, nullable=False
    )
    deterministic_totals: Mapped[dict[str, Any]] = mapped_column(
        JSONType, default=dict, nullable=False
    )
    prompt_injection_detected: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False, index=True
    )
    security_warnings: Mapped[list[str]] = mapped_column(
        JSONType, default=list, nullable=False
    )
    missing_fields: Mapped[list[str]] = mapped_column(
        JSONType, default=list, nullable=False
    )

    line_items: Mapped[list["QuotationLineItem"]] = relationship(
        back_populates="quotation",
        cascade="all, delete-orphan",
        order_by="QuotationLineItem.created_at",
    )


class QuotationLineItem(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Normalized extracted & deterministically priced line item on a SupplierQuotation."""

    __tablename__ = "quotation_line_items"

    quotation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("supplier_quotations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_name: Mapped[str] = mapped_column(String(220), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    tax_rate_percent: Mapped[Decimal] = mapped_column(
        Numeric(6, 3), default=Decimal("0.000"), nullable=False
    )
    line_total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    availability_status: Mapped[str] = mapped_column(
        String(32), default="in_stock", nullable=False
    )

    quotation: Mapped[SupplierQuotation] = relationship(back_populates="line_items")
