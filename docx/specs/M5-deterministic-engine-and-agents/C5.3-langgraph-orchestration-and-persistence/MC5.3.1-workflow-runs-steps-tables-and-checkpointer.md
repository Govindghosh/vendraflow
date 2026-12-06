# MC5.3.1 - Workflow Runs, Steps Tables & LangGraph PostgresSaver

**Module:** M5-deterministic-engine-and-agents | **Chunk:** C5.3-langgraph-orchestration-and-persistence

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/workflow.py` + Alembic migration):**
   - `workflow_runs` (`TenantScopedMixin`): `purchase_request_id` (FK), `thread_id` (str, unique), `initiated_by` (FK -> `users.id`), `status` (`pending|running|paused_hitl|completed|failed|rejected`), `current_stage` (str), `weights_config` (JSONB), `final_recommendation_json` (JSONB), `draft_po_payload` (JSONB), `error_message` (nullable text), `simulate_fail_stage` (nullable str, for recovery demos/tests), `started_at`, `completed_at`, `created_at`.
   - `workflow_steps` (`TenantScopedMixin`): `workflow_run_id` (FK), `stage_name` (`document_extraction|supplier_comparison|policy_verification|deterministic_scoring_and_draft|hitl_approval`), `stage_order` (int), `status` (`pending|running|completed|failed|skipped`), `attempt_count` (int, default 0), `input_summary_json` (JSONB), `output_json` (JSONB), `error_message` (nullable text), `started_at`, `completed_at`.
   - LangGraph `PostgresSaver` checkpointer tables (`checkpoints`, `checkpoint_blobs`, `checkpoint_writes`) initialized in Postgres at startup.

## Verification Gate
- Alembic migration creates `workflow_runs` and `workflow_steps`, and `PostgresSaver.setup()` succeeds cleanly on Postgres.
