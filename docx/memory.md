# VendraFlow - Persistent Memory (Active Brain)

## Resume Point
- **Current Task & Status:** `M0` and `M1` (+ Demo 3-org/21-user Seeder `SEED-1`) COMPLETE, verified (`pytest` 10/10 passed, `ruff` 0 errors, Next.js `tsc --noEmit` & `next build` passed on 7 routes), and pushed to `origin main`. Ready to begin `M2` (Suppliers) and `M3` (Purchase Requests).
- **Layers Completed:**
  - `docx/` Active Brain (66 files)
  - `M0` (`MC0.1.1`..`MC0.3.2`): Infra, DB base, `TenantRepository`, `LLMGateway` (`gemini`+`mock`), `ai_execution_logs`, Next.js `AppShell` + `api-client.ts`
  - `M1` (`MC1.1.1`..`MC1.3.2` + `SEED-1`): `organizations`, `users`, bcrypt + JWT auth, 5-role RBAC `deps.py`, `/auth/*`, `/organizations/*`, `/users/*`, `demo_users.py` seeder, `/login` Demo Role Switcher, `/settings/team`, `/dashboard` landing shell.
- **Layers Remaining:**
  - `M2` (Suppliers), `M3` (Purchase Requests), `M4` (Quotation Extraction + Hybrid RAG), `M5` (Deterministic Engine + Tools + LangGraph), `Full Synthetic Seeder`, `M6` (HITL + POs), `M7` (Dashboard + Observability), `M8` (Suite, 17 Evals, CI, README, Demo).
- **Broken Build / Test State:** None in code checks. Note: Docker Desktop / local Postgres is not installed on this Windows host, so `docker compose up` and live `pgvector` runs require a host with Docker Desktop (or installing Docker Desktop).
- **Decisions Pending User Input:** None.
- **Next Concrete Action:** Build `M2` (`suppliers` model, migration `0003`, search/filter/compare API, `/suppliers` & `/suppliers/[id]` UI) and `M3` (`purchase_requests`, `pr_line_items`, `pr_status_history`, state machine, `/purchase-requests` & `/[id]` UI).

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
