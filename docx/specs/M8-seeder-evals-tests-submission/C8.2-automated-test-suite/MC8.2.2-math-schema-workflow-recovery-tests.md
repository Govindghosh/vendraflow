# MC8.2.2 - Automated Tests: Pricing Math, Extraction Schemas, Prompt Injection & Workflow Recovery

**Module:** M8-seeder-evals-tests-submission | **Chunk:** C8.2-automated-test-suite

## Lifecycle Specification
- **Test Files (`backend/tests/test_pricing_and_schemas.py`, `test_prompt_injection.py`, `test_workflow_recovery.py`):**
  - Deterministic Decimal math tests (line totals, taxes, discounts, shipping, budget variance, savings, weight-slider re-ranking).
  - Strict Pydantic extraction validation tests (clean PDF/TXT/MD, missing fields, malformed non-quotation rejection).
  - Prompt injection defense tests (poisoned quotation triggers `injection_detected=True`, cannot alter extracted numbers, cannot rank #1 over cheaper compliant supplier, cannot invoke tools).
  - Persistent workflow execution & recovery tests: Stage-3 failure simulation -> `POST /resume` skips completed Stages 1-2 (`attempt_count=1`) and completes from Stage 3 -> pauses at `paused_hitl` -> PO finalization blocked until HITL approval -> HITL correction recalculates totals -> immutable PO snapshot created.

## Verification Gate
- Full `pytest -v` passes offline (`AI_PROVIDER=mock`) in under 30 seconds.
