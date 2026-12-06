from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, TypeVar
from uuid import UUID, uuid4

from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session

from app.core.exceptions import AppError, ForbiddenError, HITLApprovalRequiredError
from app.models.user import UserRole
from app.services.ai_log_service import record_ai_execution

InputT = TypeVar("InputT", bound=BaseModel)


@dataclass(frozen=True)
class ToolExecutionContext:
    """Verified security context passed to every permission-checked AI tool."""

    user_id: UUID
    organization_id: UUID
    user_role: UserRole
    workflow_run_id: UUID | None = None
    human_confirmed: bool = False


@dataclass(frozen=True)
class GuardedToolSpec[InputT: BaseModel]:
    name: str
    description: str
    input_schema: type[InputT]
    allowed_roles: frozenset[UserRole]
    mutates_data: bool
    handler: Callable[[Session, ToolExecutionContext, InputT], Awaitable[dict[str, Any]]]


async def execute_guarded_tool(
    db: Session,
    spec: GuardedToolSpec[Any],
    raw_args: dict[str, Any],
    ctx: ToolExecutionContext,
) -> dict[str, Any]:
    """Validate Pydantic inputs, enforce RBAC + tenant context + HITL gate, and audit call."""
    trace_id = str(uuid4())
    arg_keys = sorted(str(k) for k in raw_args.keys())

    if ctx.user_role not in spec.allowed_roles:
        record_ai_execution(
            db,
            organization_id=ctx.organization_id,
            workflow_run_id=ctx.workflow_run_id,
            trace_id=trace_id,
            agent_name=f"tool:{spec.name}",
            provider="internal_tool",
            model_name="tool-guard",
            fallback_used=False,
            prompt_version="tool-v1",
            input_tokens=0,
            output_tokens=0,
            latency_ms=1,
            status="failed",
            error_code="FORBIDDEN",
            tool_calls_meta=[{"tool_name": spec.name, "status": "forbidden", "arg_keys": arg_keys}],
        )
        raise ForbiddenError(
            f"Role '{ctx.user_role.value}' is not authorized to invoke tool '{spec.name}'."
        )

    try:
        validated = spec.input_schema.model_validate(raw_args)
    except ValidationError as exc:
        raise AppError(
            "VALIDATION_ERROR",
            f"Tool '{spec.name}' input validation failed.",
            status_code=422,
            details=[
                {"msg": str(err.get("msg")), "loc": list(err.get("loc", []))}
                for err in exc.errors()
            ],
        ) from exc

    if spec.mutates_data and not ctx.human_confirmed:
        record_ai_execution(
            db,
            organization_id=ctx.organization_id,
            workflow_run_id=ctx.workflow_run_id,
            trace_id=trace_id,
            agent_name=f"tool:{spec.name}",
            provider="internal_tool",
            model_name="tool-guard",
            fallback_used=False,
            prompt_version="tool-v1",
            input_tokens=0,
            output_tokens=0,
            latency_ms=1,
            status="failed",
            error_code="HITL_APPROVAL_REQUIRED",
            tool_calls_meta=[
                {"tool_name": spec.name, "status": "blocked_unconfirmed", "arg_keys": arg_keys}
            ],
        )
        raise HITLApprovalRequiredError(
            f"Tool '{spec.name}' requires explicit human confirmation before mutating data."
        )

    result = await spec.handler(db, ctx, validated)
    record_ai_execution(
        db,
        organization_id=ctx.organization_id,
        workflow_run_id=ctx.workflow_run_id,
        trace_id=trace_id,
        agent_name=f"tool:{spec.name}",
        provider="internal_tool",
        model_name="tool-guard",
        fallback_used=False,
        prompt_version="tool-v1",
        input_tokens=0,
        output_tokens=0,
        latency_ms=2,
        status="success",
        tool_calls_meta=[{"tool_name": spec.name, "status": "success", "arg_keys": arg_keys}],
    )
    return result
