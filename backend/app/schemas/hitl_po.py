from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.purchase_order import HITLDecision, POStatus


class QuotationLineCorrection(BaseModel):
    line_item_id: UUID | None = None
    product_name: str | None = Field(default=None, min_length=1, max_length=220)
    quantity: Decimal | None = Field(default=None, gt=0)
    unit_price: Decimal | None = Field(default=None, ge=0)
    tax_rate_percent: Decimal | None = Field(default=None, ge=0, le=100)


class QuotationCorrectionsPayload(BaseModel):
    delivery_lead_days: int | None = Field(default=None, ge=1, le=365)
    payment_terms: str | None = Field(default=None, min_length=2, max_length=80)
    shipping_cost: Decimal | None = Field(default=None, ge=0)
    discount_amount: Decimal | None = Field(default=None, ge=0)
    line_updates: list[QuotationLineCorrection] = Field(default_factory=list)


class HITLDecisionRequest(BaseModel):
    decision: Literal["approved", "rejected", "corrected"]
    selected_quotation_id: UUID | None = None
    corrections: QuotationCorrectionsPayload | None = None
    comments: str = Field(default="", max_length=2000)
    approve_after_correction: bool = False


class HITLReviewDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    workflow_run_id: UUID
    reviewer_id: UUID
    decision: HITLDecision
    selected_quotation_id: UUID | None
    corrections_json: dict[str, Any]
    comments: str
    created_at: datetime


class POLineItemDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_name: str
    quantity: Decimal
    unit_price: Decimal
    tax_rate_percent: Decimal
    line_total: Decimal
    tax_amount: Decimal


class PurchaseOrderDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    po_number: str
    purchase_request_id: UUID
    workflow_run_id: UUID | None
    supplier_id: UUID
    approved_quotation_id: UUID | None
    hitl_review_id: UUID | None
    approved_by: UUID
    status: POStatus
    subtotal: Decimal
    tax_amount: Decimal
    shipping_cost: Decimal
    discount_amount: Decimal
    grand_total: Decimal
    currency: str
    immutable_snapshot: dict[str, Any]
    issued_at: datetime
    line_items: list[POLineItemDTO]
    created_at: datetime


class PurchaseOrderFinalizeRequest(BaseModel):
    workflow_run_id: UUID
    selected_quotation_id: UUID | None = None
    comments: str = Field(default="", max_length=1000)


class HITLDecisionResponseDTO(BaseModel):
    workflow_status: str
    review: HITLReviewDTO
    purchase_order: PurchaseOrderDTO | None = None
