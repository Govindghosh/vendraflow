from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.workflow import WorkflowRunStatus, WorkflowStepStatus


class ScoringWeightsInput(BaseModel):
    cost: Decimal = Field(default=Decimal("35"), ge=0, le=100)
    delivery: Decimal = Field(default=Decimal("20"), ge=0, le=100)
    availability: Decimal = Field(default=Decimal("15"), ge=0, le=100)
    payment_terms: Decimal = Field(default=Decimal("15"), ge=0, le=100)
    performance: Decimal = Field(default=Decimal("15"), ge=0, le=100)


class WorkflowRunRequest(BaseModel):
    purchase_request_id: UUID
    weights: ScoringWeightsInput = Field(default_factory=ScoringWeightsInput)
    simulate_fail_stage: str | None = Field(default=None, max_length=64)
    execute_sync: bool = False


class WorkflowStepDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    stage_name: str
    stage_order: int
    status: WorkflowStepStatus
    attempt_count: int
    input_summary_json: dict[str, Any]
    output_json: dict[str, Any]
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None


class WorkflowRunDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    purchase_request_id: UUID
    thread_id: str
    initiated_by: UUID
    status: WorkflowRunStatus
    current_stage: str
    weights_config: dict[str, Any]
    final_recommendation_json: dict[str, Any]
    draft_po_payload: dict[str, Any]
    error_message: str | None
    simulate_fail_stage: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class WorkflowRunDetailDTO(WorkflowRunDTO):
    steps: list[WorkflowStepDTO]
