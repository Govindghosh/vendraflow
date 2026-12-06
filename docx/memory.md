# VendraFlow - Persistent Memory (Active Brain)

## Resume Point
- **Current Task & Status:** `M4` (AI Doc Processing, Prompt-Injection Guard & Hybrid RAG) and `M5` (Deterministic Engine, 3 Guarded Tools & LangGraph Parallel Resumable Workflow) COMPLETE and verified (`pytest` 18/18 passed, `ruff` 0 errors, Next.js `tsc --noEmit` & `next build` passed across 11 routes).
- **Layers Completed:**
  - `M0`, `M1` + `SEED-1` (3 orgs, 21 users), separated `.env.example` files, `M2` (Suppliers), `M3` (Purchase Requests)
  - `M4`: `pr_supporting_attachments`, `supplier_quotations`, `quotation_line_items`, `knowledge_documents`, `knowledge_chunks` (`vector(768)` + `tsvector`), migration `0005`, `doc_parser.py`, `sanitizer.py`, `extraction_agent.py`, `kb_service.py`, `rag_service.py`, `/knowledge-base` UI & PR quotation/attachment panel.
  - `M5`: `pricing_engine.py`, `tool_guard.py`, `tools.py` (3 core tools + confirmation gate), `policy_agent.py`, `comparison_agent.py`, `graph.py` (LangGraph parallel branches + `interrupt()` + `PostgresSaver`/`MemorySaver`), `workflow_runs`, `workflow_steps`, migration `0006`, `/workflows/*` API, PR workflow launcher.
- **Layers Remaining:**
  - Live Docker `pgvector/pg16` verification (once Docker Desktop is installed by user)
  - `M6` (HITL Review/Edit + Immutable Purchase Orders), `M7` (Executive Dashboard + AI Observability UI), **Pulled-forward Full Synthetic Seeder** (once M6 PO tables exist or split pre-M6 + PO seed), `M8` (17 AI Evals runner, CI, README, local-path cleanup in `docx/`, Demo).
- **Broken Build / Test State:** None in host Python/Node checks. Docker Desktop not yet installed on Windows host (`docker` CLI unavailable).
- **Decisions Pending User Input:** Confirm Docker Desktop installation status so we can boot `pgvector/pg16` live, then run Full Seeder + `M6` + `M7`.
- **Next Concrete Action:** Build `M6` (`hitl_reviews`, `purchase_orders`, `po_line_items`, `/workflows/[id]` HITL inspector & weight sliders UI, `/purchase-orders/[id]` printable snapshot), then run the Full Synthetic Seeder (30+ suppliers, 50+ PRs, 30+ quotes incl. poisoned quote, 10+ policies, 20+ POs) and verify `M7`!

---

## Current Project State
- Workspace: `D:\DC-STUDIO\vendraflow`
- Remote repo target: `https://github.com/Govindghosh/vendraflow.git` (branch `main`)
- Python 3.14.0 and Node v22.16.0 / npm 10.9.2 installed on host.
- Submission deadline: Monday, 7 December 2026, 6:00 PM IST.

---

## Architectural and Product Decisions Log

| Date | Decision | Rationale | Files Impacted |
|---|---|---|---|
| 2026-12-06 | Locked Option A: FastAPI + LangGraph (Python) + Postgres/pgvector + Next.js TS | Matches all 40 mini-chunk specs, native `PostgresSaver`, `interrupt()` HITL, Pydantic strict extraction, `Decimal` math | `docx/architecture.md`, `docx/task.md`, `docx/plans/execution-timeline.md` |
| 2026-12-06 | Pulled seeding forward into two stages | Demo orgs + 5-role users right after `M1` enables immediate live RBAC/UI verification; full synthetic seeder right after `M5` lets `M6`/`M7` verify on realistic data | `docx/task.md`, `docx/plans/execution-timeline.md` |
| 2026-12-06 | Module-by-module build & Git push cadence | Avoids pause overhead across 40 mini-chunks while maintaining clean progressive commit history on GitHub | `docx/plans/execution-timeline.md` |

---

## Root-Cause Bug and Regression Log
- None yet.

---

## Active Documentation Index
- [prd.md](file:///D:/DC-STUDIO/vendraflow/docx/prd.md)
- [architecture.md](file:///D:/DC-STUDIO/vendraflow/docx/architecture.md)
- [registry.md](file:///D:/DC-STUDIO/vendraflow/docx/registry.md)
- [rule.md](file:///D:/DC-STUDIO/vendraflow/docx/rule.md)
- [design.md](file:///D:/DC-STUDIO/vendraflow/docx/design.md)
- [task.md](file:///D:/DC-STUDIO/vendraflow/docx/task.md)
- [memory.md](file:///D:/DC-STUDIO/vendraflow/docx/memory.md)
- [execution-timeline.md](file:///D:/DC-STUDIO/vendraflow/docx/plans/execution-timeline.md)
- [security-and-evals-matrix.md](file:///D:/DC-STUDIO/vendraflow/docx/audits/security-and-evals-matrix.md)
- [specs/README.md](file:///D:/DC-STUDIO/vendraflow/docx/specs/README.md)

---

## Session Changelog
- **2026-12-06 (Turn 2):** Locked Option A stack, updated `execution-timeline.md`, `task.md`, and `memory.md` with pulled-forward seeding (`post-M1` & `post-M5`) and module-level Git push cadence.
