# MC0.3.2 - AI Execution Logs Model & Secret-Safe Redaction

**Module:** M0-foundation-infra | **Chunk:** C0.3-ai-provider-observability-core

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/ai_log.py` + Alembic migration):**
   - `ai_execution_logs`: `id`, `organization_id` (FK), `workflow_run_id` (nullable UUID), `trace_id` (str), `agent_name` (str), `provider` (str), `model_name` (str), `fallback_used` (bool), `prompt_version` (str), `input_tokens` (int), `output_tokens` (int), `estimated_cost_usd` (Numeric(12,6)), `latency_ms` (int), `status` (`success|failed|rate_limited|timeout`), `error_code` (nullable str), `tool_calls_json` (JSONB - sanitized tool name & status only), `injection_flagged` (bool), `created_at`.
2. **Service (`backend/app/services/ai_log_service.py` + `backend/app/ai/pricing.py`):**
   - Computes `estimated_cost_usd` deterministically from model token pricing table.
   - Enforces redaction: never accepts or persists raw quotation text, policy content, or prompt user payloads inside `ai_execution_logs` or `stdout`.
3. **Cross-Module Connections:** Automatically called on every `LLMGateway` invocation (both success and failure) and read by `M7` (`/observability` & `/dashboard`).

## Verification Gate
- Unit test runs `LLMGateway` with sensitive marker `"CONFIDENTIAL_PRICE_SECRET"` inside prompt text and asserts `ai_execution_logs` + captured stdout contain zero occurrences of `"CONFIDENTIAL_PRICE_SECRET"`.
