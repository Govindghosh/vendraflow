# VendraFlow - Persistent Memory (Active Brain)

## Resume Point
- **Current Task & Status:** `M0`, `M1` (+ 3-org/21-user demo seed), `M2` (Suppliers), and `M3` (Purchase Requests) COMPLETE (`pytest` 12/12 passed, `ruff` 0 errors, Next.js build verifying). Ready to push `M3` and boot Docker Postgres/pgvector for `M4` (Document Parsing, Prompt-Injection Guard & Hybrid RAG) and `M5` (Deterministic Engine, Tools & LangGraph).
- **Layers Completed:**
  - `M0`, `M1` + `SEED-1`, separated `.env.example` files (`backend/`, `frontend/`, root)
  - `M2`: `suppliers` model, migration `0003`, `SupplierRepository`, search/filter/compare API, `/suppliers` & `/suppliers/[id]` UI
  - `M3`: `purchase_requests`, `pr_line_items`, `pr_status_history`, migration `0004`, `PurchaseRequestRepository`, validated state machine & routes, `/purchase-requests`, `/new`, `/[id]` UI
- **Layers Remaining:**
  - `M4` (Quotation Extraction + Hybrid RAG), `M5` (Deterministic Engine + Tools + LangGraph), `Full Synthetic Seeder`, `M6` (HITL + POs), `M7` (Dashboard + Observability), `M8` (Suite, 17 Evals, CI, README, local-path cleanup in `docx/`, Demo).
- **Broken Build / Test State:** None on Python/Node checks. Awaiting Docker Desktop boot on host to run live `docker compose up --build` against `pgvector/pg16` before `M4`.
- **Decisions Pending User Input:** None.
- **Next Concrete Action:** Push `M3` to `origin main`, verify live Docker `pgvector/pg16` if Docker Desktop is ready, then execute `M4` (`C4.1` & `C4.2`) and `M5` (`C5.1`..`C5.3`).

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
