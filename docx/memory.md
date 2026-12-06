# VendraFlow - Persistent Memory (Active Brain)

## Resume Point
- **Current Task & Status:** `M0` (`C0.1` + `C0.2` + `C0.3`) COMPLETE and verified (`pytest` 7/7 passed, `ruff` 0 errors, Next.js `tsc --noEmit` & `next build` passed). Ready to commit/push `M0` and start `M1` (`Auth & 5-Role RBAC` + immediate 3-org/21-user demo seed).
- **Layers Completed:**
  - `docx/` Active Brain (66 files)
  - `M0` (`MC0.1.1`..`MC0.3.2`): `.gitignore`, `.env.example`, `docker-compose.yml`, `backend/app/main.py`, `core/*`, `db/*`, `models/ai_log.py`, `repositories/base.py`, `ai/gateway.py`, `ai/pricing.py`, `services/ai_log_service.py`, `api/v1/health.py`, `alembic/versions/0001_m0_foundation.py`, `frontend/` Next.js skeleton + `AppShell` + `api-client.ts`.
- **Layers Remaining:**
  - `M1` + Demo Users Seed, `M2`, `M3`, `M4`, `M5` + Full Synthetic Seeder, `M6`, `M7`, `M8`.
- **Broken Build / Test State:** None on host Python/Node checks. Note: Docker Desktop and local PostgreSQL are NOT installed on this Windows host, so `docker compose up` and live `pgvector` execution cannot run on this machine until Docker Desktop is installed; unit/integration tests use SQLAlchemy SQLite test harness + `AI_PROVIDER=mock`, and Docker/Alembic configs are kept strictly Postgres+pgvector compliant.
- **Decisions Pending User Input:** None.
- **Next Concrete Action:** Initialize Git (`main` -> `origin`), commit & push `M0`, then build `M1` (`organizations`, `users`, JWT auth, 5-role RBAC, `/login` with Demo Role Switcher, `/settings/team`, and demo seed CLI).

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
