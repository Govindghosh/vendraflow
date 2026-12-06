# Registry: M5 - Deterministic Engine, AI Tools & LangGraph Workflow

**Last verified:** 2026-12-06 / M5 verified (`pytest` 18/18, `ruff` 0 errors, `next build` pass)

## 1. Database Models (`[VERIFIED]`)
- `WorkflowRun` (`workflow_runs`), `WorkflowStep` (`workflow_steps`), `WorkflowRunStatus`, `WorkflowStepStatus` in [workflow.py](file:///D:/DC-STUDIO/vendraflow/backend/app/models/workflow.py).
- Migration: [0006_m5_workflows.py](file:///D:/DC-STUDIO/vendraflow/backend/alembic/versions/0006_m5_workflows.py).

## 2. Deterministic Engine, Guarded Tools & LangGraph (`[VERIFIED]`)
- [pricing_engine.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/pricing_engine.py): `compute_quotation_financials`, `score_and_rank_quotations`, `ScoringWeightsConfig`.
- [tool_guard.py](file:///D:/DC-STUDIO/vendraflow/backend/app/ai/tool_guard.py) & [tools.py](file:///D:/DC-STUDIO/vendraflow/backend/app/ai/tools.py): `get_authorized_suppliers`, `search_procurement_policies`, `prepare_draft_po`, `commit_purchase_order` (human confirmation gate).
- [policy_agent.py](file:///D:/DC-STUDIO/vendraflow/backend/app/ai/agents/policy_agent.py) & [comparison_agent.py](file:///D:/DC-STUDIO/vendraflow/backend/app/ai/agents/comparison_agent.py).
- [graph.py](file:///D:/DC-STUDIO/vendraflow/backend/app/ai/graph.py): Parallel LangGraph StateGraph (`document_extraction` -> parallel `policy_verification` + `supplier_comparison` -> `deterministic_scoring_and_draft` -> `hitl_approval` `interrupt()`), `PostgresSaver` / `MemorySaver` checkpointer.
- [workflow_repo.py](file:///D:/DC-STUDIO/vendraflow/backend/app/repositories/workflow_repo.py) & [workflow_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/workflow_service.py): Async execution, stage-level resume without re-running completed stages, weight recalculation.

## 3. Controllers & Routes (`[VERIFIED]`)
- [workflows.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/workflows.py): `GET /workflows`, `POST /workflows/run`, `GET /workflows/{workflow_id}`, `POST /workflows/{workflow_id}/resume`, `POST /workflows/{workflow_id}/recalculate`.

## 4. Client API & Frontend Hook (`[VERIFIED]`)
- [types/workflow.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/types/workflow.ts), [lib/api/workflows.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/api/workflows.ts), and workflow launcher inside [QuotationUploadPanel.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/components/quotations/QuotationUploadPanel.tsx).
