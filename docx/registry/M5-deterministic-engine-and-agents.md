# Registry: M5 - Deterministic Engine, AI Tools & LangGraph Workflow

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Database Models (`[PLANNED]`)
- `workflow_runs` (`backend/app/models/workflow.py`): `id`, `organization_id`, `purchase_request_id`, `thread_id`, `initiated_by`, `status` (`pending|running|paused_hitl|completed|failed|rejected`), `current_stage`, `weights_config` (JSONB), `final_recommendation_json` (JSONB), `draft_po_payload` (JSONB), `error_message`, `started_at`, `completed_at`, `created_at`.
- `workflow_steps` (`backend/app/models/workflow.py`): `id`, `organization_id`, `workflow_run_id`, `stage_name`, `stage_order`, `status` (`pending|running|completed|failed|skipped`), `attempt_count`, `input_summary_json`, `output_json`, `error_message`, `started_at`, `completed_at`.
- LangGraph checkpoint tables managed by `PostgresSaver`.

## 2. Pure Engine, Tools & Agents (`[PLANNED]`)
- `backend/app/services/pricing_engine.py`: Pure `Decimal` line math, tax, shipping, discount, budget variance, savings, and 5-criteria configurable weighted supplier scorer.
- `backend/app/ai/tools.py`:
  1. `lookup_authorized_suppliers`
  2. `search_procurement_policies`
  3. `prepare_draft_purchase_order` (returns unpersisted draft payload requiring HITL confirmation)
- `backend/app/ai/graph.py`: LangGraph StateGraph coordinating:
  - Stage 1: `DocumentExtractionAgent`
  - Stage 2A & 2B (parallel): `SupplierComparisonAgent` & `PolicyVerificationAgent`
  - Stage 3: `DeterministicScoringAndDraftPrep`
  - Stage 4: `HITLApprovalGate` (`interrupt()`)
- `backend/app/services/workflow_service.py`: Async background runner, simulated stage failure hook (for testing/demo recovery), and `resume_workflow` skipping completed stages.

## 3. Routes & UI (`[PLANNED]`)
- `POST /api/v1/workflows/run`, `GET /api/v1/workflows`, `GET /api/v1/workflows/{id}`, `POST /api/v1/workflows/{id}/resume`, `POST /api/v1/workflows/{id}/recalculate` (weight sliders).
- UI in `/workflows` and `/workflows/[id]` (plus trigger from `/purchase-requests/[id]`).
