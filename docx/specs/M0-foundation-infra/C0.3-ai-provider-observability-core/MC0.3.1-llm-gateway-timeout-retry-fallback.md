# MC0.3.1 - LLM Gateway with Timeout, Retry, Rate-Limit Handling & Fallback

**Module:** M0-foundation-infra | **Chunk:** C0.3-ai-provider-observability-core

## 6-Layer Lifecycle Specification
1. **Service (`backend/app/ai/gateway.py`):**
   - Unified `LLMGateway` supporting `AI_PROVIDER=gemini` and `AI_PROVIDER=mock`.
   - `generate_structured(prompt, system_prompt, response_schema, agent_name, org_id, workflow_run_id=None)`:
     - Wraps Gemini API calls with `asyncio.wait_for(..., timeout=AI_REQUEST_TIMEOUT_SECONDS)`.
     - Retries transient timeouts and HTTP `429` rate limits with exponential backoff (`1s`, `2s`, `4s`) up to `AI_MAX_RETRIES`.
     - If primary model (`gemini-2.5-flash`) exhausts retries or fails with recoverable error, automatically invokes `GEMINI_FALLBACK_MODEL` (`gemini-2.0-flash`) and marks `fallback_used=True`.
     - Validates response strictly against `response_schema` (Pydantic).
   - `embed_texts(texts, org_id)`: Uses `text-embedding-004` (768-dim) in `gemini` mode or deterministic normalized hash-projection vector (768-dim) in `mock` mode so semantic search works deterministically offline in tests.
   - Mock mode (`AI_PROVIDER=mock`): Deterministic rule-based structured outputs + simulated latency/tokens + failure injection flag (`simulate_failure_stage`) for recovery tests.

## Cross-Module Connections
- Used by `M4` (Extraction & KB Embeddings/RAG) and `M5` (3 LangGraph Agents).

## Verification Gate
- Unit tests verify timeout retry, fallback model activation, 429 handling, and deterministic 768-dim mock embeddings.
