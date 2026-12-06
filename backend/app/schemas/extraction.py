from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class ExtractedLineItemSchema(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=220)
    quantity: Decimal = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)
    tax_rate_percent: Decimal = Field(default=Decimal("0.00"), ge=0, le=100)
    availability_status: Literal["in_stock", "limited", "backordered", "unknown"] = "in_stock"


class ExtractedQuotationSchema(BaseModel):
    """Strict schema output for Document Extraction Agent (zero recommendation/tool fields)."""

    supplier_reference: str = Field(default="", max_length=120)
    currency: str = Field(default="USD", max_length=8)
    line_items: list[ExtractedLineItemSchema] = Field(..., min_length=1)
    shipping_cost: Decimal = Field(default=Decimal("0.00"), ge=0)
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    delivery_lead_days: int | None = Field(default=None, ge=1, le=365)
    payment_terms: str | None = Field(default=None, max_length=80)
    warranty_terms: str | None = Field(default=None, max_length=240)
    contractual_conditions: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)
