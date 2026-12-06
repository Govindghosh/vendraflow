# MC5.2.1 - Permission-Checked AI Tool Registry & Confirmation Guard

**Module:** M5-deterministic-engine-and-agents | **Chunk:** C5.2-permission-checked-ai-tools

## 6-Layer Lifecycle Specification
1. **Service (`backend/app/ai/tool_guard.py`):**
   - `ToolExecutionContext(user_id, organization_id, user_role, workflow_run_id, human_confirmed: bool)`.
   - `execute_guarded_tool(tool_name, args_dict, ctx)`:
     1. Validates `args_dict` against the tool's strict Pydantic input schema (`VALIDATION_ERROR` on invalid input).
     2. Checks `ctx.user_role in tool.allowed_roles` (`FORBIDDEN` if unauthorized, e.g., `employee` calling PO prep tool).
     3. Enforces `ctx.organization_id` injection (cannot be overridden by tool args).
     4. For data-modifying tools (`requires_human_confirmation=True`), refuses final DB write unless `ctx.human_confirmed=True`—allowing only `draft_pending_confirmation` return during automated workflow execution.
     5. Logs sanitized tool call metadata (`tool_name`, `status`, `arg_keys`) into `ai_execution_logs`.

## Verification Gate
- Unit tests verify invalid tool input fails Pydantic validation, unauthorized role returns `PermissionError`, and unconfirmed mutation cannot commit final PO rows.
