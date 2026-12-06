from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.quotation import ExtractionStatus


class PRSupportingAttachmentDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    purchase_request_id: UUID
    file_name: str
    file_type: str
    file_hash_sha256: str
    extracted_summary: str
    char_count: int
    created_at: datetime


class QuotationLineItemDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_name: str
    quantity: Decimal
    unit_price: Decimal
    tax_rate_percent: Decimal
    line_total: Decimal
    tax_amount: Decimal
    availability_status: str


class SupplierQuotationDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    purchase_request_id: UUID
    supplier_id: UUID
    uploaded_by: UUID
    file_name: str
    file_type: str
    file_hash_sha256: str
    raw_text_length: int
    extraction_status: ExtractionStatus
    extracted_payload: dict[str, Any]
    deterministic_totals: dict[str, Any]
    prompt_injection_detected: bool
    security_warnings: list[str]
    missing_fields: list[str]
    line_items: list[QuotationLineItemDTO]
    created_at: datetime
    updated_at: datetime
