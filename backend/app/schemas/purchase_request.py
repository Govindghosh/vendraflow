from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.purchase_request import PRPriority, PRStatus


class PRLineItemInput(BaseModel):
    item_name: str = Field(..., min_length=1, max_length=200)
    sku_or_spec: str = Field(default="", max_length=120)
    quantity: Decimal = Field(..., gt=0)
    unit: str = Field(default="units", min_length=1, max_length=32)
    target_unit_price: Decimal = Field(..., ge=0)


class PRSupportingDocInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=180)
    reference_note: str = Field(default="", max_length=500)


class PRCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    department: str = Field(..., min_length=2, max_length=100)
    priority: PRPriority = PRPriority.MEDIUM
    estimated_budget: Decimal = Field(..., gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=8)
    expected_delivery_date: date
    justification: str = Field(default="", max_length=3000)
    supporting_notes: str = Field(default="", max_length=3000)
    supporting_docs: list[PRSupportingDocInput] = Field(default_factory=list)
    line_items: list[PRLineItemInput] = Field(..., min_length=1)
    submit_immediately: bool = False


class PRUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    department: str | None = Field(default=None, min_length=2, max_length=100)
    priority: PRPriority | None = None
    estimated_budget: Decimal | None = Field(default=None, gt=0)
    expected_delivery_date: date | None = None
    justification: str | None = Field(default=None, max_length=3000)
    supporting_notes: str | None = Field(default=None, max_length=3000)
    supporting_docs: list[PRSupportingDocInput] | None = None
    line_items: list[PRLineItemInput] | None = None


class PRTransitionRequest(BaseModel):
    comment: str = Field(default="", max_length=1000)


class PRLineItemDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    item_name: str
    sku_or_spec: str
    quantity: Decimal
    unit: str
    target_unit_price: Decimal


class PRStatusHistoryDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    from_status: str | None
    to_status: str
    changed_by: UUID
    comment: str
    created_at: datetime


class PRDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    pr_number: str
    requester_id: UUID
    title: str
    department: str
    priority: PRPriority
    estimated_budget: Decimal
    currency: str
    expected_delivery_date: date
    justification: str
    supporting_notes: str
    supporting_docs: list[dict[str, Any]]
    status: PRStatus
    reviewer_id: UUID | None
    rejection_reason: str | None
    created_at: datetime
    updated_at: datetime


class PRDetailDTO(PRDTO):
    line_items: list[PRLineItemDTO]
    status_history: list[PRStatusHistoryDTO]
