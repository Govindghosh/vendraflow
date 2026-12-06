from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.supplier import RiskLevel


class SuppliedProductItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    sku: str = Field(default="", max_length=64)
    unit_price_hint: Decimal | None = Field(default=None, ge=0)


class SupplierCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=180)
    code: str = Field(..., min_length=2, max_length=48)
    contact_name: str = Field(..., min_length=2, max_length=140)
    contact_email: str = Field(..., min_length=3, max_length=255)
    contact_phone: str = Field(default="", max_length=40)
    categories: list[str] = Field(default_factory=list)
    supplied_products: list[SuppliedProductItem] = Field(default_factory=list)
    payment_terms: str = Field(default="Net 30", min_length=2, max_length=64)
    default_lead_time_days: int = Field(default=14, ge=1, le=365)
    delivery_performance_score: Decimal = Field(default=Decimal("90.00"), ge=0, le=100)
    quality_rating: Decimal = Field(default=Decimal("4.20"), ge=0, le=5)
    risk_level: RiskLevel = RiskLevel.LOW
    notes: str = Field(default="", max_length=2000)


class SupplierUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    contact_name: str | None = Field(default=None, min_length=2, max_length=140)
    contact_email: str | None = Field(default=None, min_length=3, max_length=255)
    contact_phone: str | None = Field(default=None, max_length=40)
    categories: list[str] | None = None
    supplied_products: list[SuppliedProductItem] | None = None
    payment_terms: str | None = Field(default=None, min_length=2, max_length=64)
    default_lead_time_days: int | None = Field(default=None, ge=1, le=365)
    delivery_performance_score: Decimal | None = Field(default=None, ge=0, le=100)
    quality_rating: Decimal | None = Field(default=None, ge=0, le=5)
    risk_level: RiskLevel | None = None
    is_active: bool | None = None
    notes: str | None = Field(default=None, max_length=2000)


class SupplierDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    name: str
    code: str
    contact_name: str
    contact_email: str
    contact_phone: str
    categories: list[str]
    supplied_products: list[dict[str, Any]]
    payment_terms: str
    default_lead_time_days: int
    delivery_performance_score: Decimal
    quality_rating: Decimal
    risk_level: RiskLevel
    is_active: bool
    notes: str
    created_at: datetime
    updated_at: datetime


class SupplierHistorySummaryDTO(BaseModel):
    total_quotations: int = 0
    total_purchase_orders: int = 0
    total_spend: Decimal = Decimal("0.00")
    recent_quotations: list[dict[str, Any]] = Field(default_factory=list)
    recent_purchase_orders: list[dict[str, Any]] = Field(default_factory=list)


class SupplierDetailDTO(BaseModel):
    supplier: SupplierDTO
    history: SupplierHistorySummaryDTO


class SupplierCompareRequest(BaseModel):
    supplier_ids: list[UUID] = Field(..., min_length=2, max_length=6)


class SupplierCompareItemDTO(BaseModel):
    supplier: SupplierDTO
    composite_profile_score: Decimal
    rank: int


class SupplierCompareResponseDTO(BaseModel):
    items: list[SupplierCompareItemDTO]
    best_overall_supplier_id: UUID
