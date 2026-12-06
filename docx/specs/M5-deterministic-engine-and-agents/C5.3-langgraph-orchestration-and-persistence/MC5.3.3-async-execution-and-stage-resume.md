# MC5.3.3 - Async Execution, Stage Tracking & Failed-Stage Resume Endpoints

**Module:** M5-deterministic-engine-and-agents | **Chunk:** C5.3-langgraph-orchestration-and-persistence

## 6-Layer Lifecycle Specification
1. **Service (`backend/app/services/workflow_service.py`):**
   - `start_workflow(org_id, user, pr_id, weights, simulate_fail_stage=None)`: Validates PR has >=1 quotation, creates `workflow_runs` + 5 `workflow_steps` rows (`pending`), enqueues async FastAPI `BackgroundTasks` execution, returns `202 Accepted` with `workflow_run_id`.
   - `resume_failed_workflow(org_id, user, workflow_run_id)`: Checks `workflow_steps`, verifies `status == failed`, loads `completed` step outputs, clears `simulate_fail_stage`, and resumes execution strictly from the failed stage WITHOUT re-running already `completed` stages (`attempt_count` on completed stages remains `1`).
   - `recalculate_weights(org_id, workflow_run_id, new_weights)`: Re-runs deterministic scoring (`MC5.1.2`) and updates `final_recommendation_json` immediately.
2. **Controller & Routes (`backend/app/api/v1/workflows.py`):**
   - `POST /api/v1/workflows/run` (`super_admin`, `org_admin`, `procurement_manager`, `employee` on own PR)
   - `GET /api/v1/workflows` (list runs in org)
   - `GET /api/v1/workflows/{workflow_id}` (full run + ordered `workflow_steps` + extracted quotes + deterministic ranking + policy citations + draft PO payload)
   - `POST /api/v1/workflows/{workflow_id}/resume` (`super_admin`, `org_admin`, `procurement_manager`, `approver`)
   - `POST /api/v1/workflows/{workflow_id}/recalculate`
3. **Client API (`frontend/src/lib/api/workflows.ts`):** Typed functions + polling helper while `status in ('pending', 'running')`.

## Verification Gate
- Integration test runs workflow with `simulate_fail_stage="policy_verification"` -> asserts Stage 1 `completed` (`attempt_count=1`) and Stage 2A `failed` -> calls `POST /resume` -> asserts Stage 1 stays `attempt_count=1` (skipped) while Stage 2A retries and completes to `paused_hitl`.
