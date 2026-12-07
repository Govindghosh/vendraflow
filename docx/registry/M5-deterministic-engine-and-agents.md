# Registry: M5 - Deterministic Engine, AI Tools & LangGraph Workflow

**Last verified:** 2026-12-07 / `AsyncCompatPostgresSaver` + `test_m5_workflows` verified (`pytest` 29/29, `ruff` 0 errors)

## 1. Database Models (`[VERIFIED]`)
- `WorkflowRun` (`workflow_runs`), `WorkflowStep` (`workflow_steps`), `WorkflowRunStatus`, `WorkflowStepStatus` in [workflow.py](../../backend/app/models/workflow.py).
- Migration: [0006_m5_workflows.py](../../backend/alembic/versions/0006_m5_workflows.py).

## 2. Deterministic Engine, Guarded Tools & LangGraph (`[VERIFIED]`)
- [pricing_engine.py](../../backend/app/services/pricing_engine.py): `compute_quotation_financials`, `score_and_rank_quotations`, `ScoringWeightsConfig`.
- [tool_guard.py](../../backend/app/ai/tool_guard.py) & [tools.py](../../backend/app/ai/tools.py): `get_authorized_suppliers`, `search_procurement_policies`, `prepare_draft_po`, `commit_purchase_order` (human confirmation gate).
- [policy_agent.py](../../backend/app/ai/agents/policy_agent.py) & [comparison_agent.py](../../backend/app/ai/agents/comparison_agent.py).
- [graph.py](../../backend/app/ai/graph.py): Parallel LangGraph StateGraph (`document_extraction` -> parallel `policy_verification` + `supplier_comparison` -> `deterministic_scoring_and_draft` -> `hitl_approval` `interrupt()`), cross-platform `AsyncCompatPostgresSaver` (`asyncio.to_thread` + `RLock` + auto-reconnect) / `MemorySaver` checkpointer.
- [workflow_repo.py](../../backend/app/repositories/workflow_repo.py) & [workflow_service.py](../../backend/app/services/workflow_service.py): Async execution, stage-level resume without re-running completed stages, weight recalculation.

## 3. Controllers & Routes (`[VERIFIED]`)
- [workflows.py](../../backend/app/api/v1/workflows.py): `GET /workflows`, `POST /workflows/run`, `GET /workflows/{workflow_id}`, `POST /workflows/{workflow_id}/resume`, `POST /workflows/{workflow_id}/recalculate`.

## 4. Client API & Frontend Hook (`[VERIFIED]`)
- [types/workflow.ts](../../frontend/src/types/workflow.ts), [lib/api/workflows.ts](../../frontend/src/lib/api/workflows.ts), and workflow launcher inside [QuotationUploadPanel.tsx](../../frontend/src/components/quotations/QuotationUploadPanel.tsx).
