from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.pricing import estimate_cost_usd
from app.models.ai_log import AIExecutionLog


def record_ai_execution(
    db: Session | None,
    *,
    organization_id: UUID,
    workflow_run_id: UUID | None,
    trace_id: str,
    agent_name: str,
    provider: str,
    model_name: str,
    fallback_used: bool,
    prompt_version: str,
    input_tokens: int,
    output_tokens: int,
    latency_ms: int,
    status: str,
    error_code: str | None = None,
    tool_calls_meta: list[dict[str, Any]] | None = None,
    injection_flagged: bool = False,
) -> AIExecutionLog | None:
    """Persist redacted AI execution telemetry without storing raw document content."""
    if db is None:
        return None

    sanitized_tools: list[dict[str, Any]] = []
    for call in tool_calls_meta or []:
        sanitized_tools.append(
            {
                "tool_name": str(call.get("tool_name", "unknown")),
                "status": str(call.get("status", "unknown")),
                "arg_keys": [str(k) for k in call.get("arg_keys", [])],
            }
        )

    entry = AIExecutionLog(
        organization_id=organization_id,
        workflow_run_id=workflow_run_id,
        trace_id=trace_id,
        agent_name=agent_name,
        provider=provider,
        model_name=model_name,
        fallback_used=fallback_used,
        prompt_version=prompt_version,
        input_tokens=max(0, input_tokens),
        output_tokens=max(0, output_tokens),
        estimated_cost_usd=estimate_cost_usd(
            model_name, max(0, input_tokens), max(0, output_tokens)
        ),
        latency_ms=max(0, latency_ms),
        status=status,
        error_code=error_code,
        tool_calls_json=sanitized_tools,
        injection_flagged=injection_flagged,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
