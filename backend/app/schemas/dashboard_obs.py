from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PendingHitlItemDTO(BaseModel):
    workflow_run_id: UUID
    purchase_request_id: UUID
    pr_number: str
    pr_title: str
    estimated_budget: Decimal
    recommended_total: str | None
    created_at: datetime


class DashboardSummaryDTO(BaseModel):
    total_purchase_requests: int
    active_suppliers: int
    pending_approvals: int
    approved_purchase_orders: int
    total_procurement_expenses: Decimal
    estimated_savings: Decimal
    ai_requests: int
    token_consumption: int
    estimated_ai_costs_usd: Decimal
    average_processing_time_ms: float
    failed_ai_requests: int
    injection_attempts_blocked: int
    pr_status_breakdown: dict[str, int]
    pending_hitl_queue: list[PendingHitlItemDTO]


class AIExecutionLogDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    workflow_run_id: UUID | None
    trace_id: str
    agent_name: str
    provider: str
    model_name: str
    fallback_used: bool
    prompt_version: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: Decimal
    latency_ms: int
    status: str
    error_code: str | None
    tool_calls_json: list[dict[str, Any]]
    injection_flagged: bool
    created_at: datetime


class ObservabilitySummaryDTO(BaseModel):
    total_requests: int
    failed_requests: int
    fallback_count: int
    injection_flagged_count: int
    total_tokens: int
    total_cost_usd: Decimal
    avg_latency_ms: float
