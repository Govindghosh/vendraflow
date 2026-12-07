# VendraFlow - Persistent Memory (Active Brain)

## Resume Point
- **Current Task & Status:** `M0`-`M7` + `M8` (`C8.1` Seeder, `C8.2` Automated Tests, `C8.3` 17-Scenario AI Evals, Mermaid Architecture Diagram, GitHub Actions CI, `README.md`, and `docx/` public repo path cleanup) COMPLETE on host SQLite/Mock AI.
- **Layers Completed:**
  - Full 6-layer stack (`M0`-`M7`), `C8.1` (`seed_all.py`), `C8.2` (`test_m8_completeness.py` + `test_m0`..`test_m8` covering all 8 required assignment areas), and `C8.3` (`evals/run_evals.py` -> `evals/results.json` & `evals/REPORT.md`, `docs/architecture-diagram.mmd`, `.github/workflows/ci.yml`, `README.md`).
- **Layers Remaining:**
  - Live Docker `pgvector/pg16` + Alembic `0001`-`0007` + `seed_all` boot verification (`docker compose up --build`) + optional live Gemini API smoke test (pending host Docker Desktop installation).
  - 5-10 min walkthrough screen recording & Google Drive submission link.
- **Broken Build / Test State:** None on host Python/Node checks (re-verifying `ruff`, `pytest`, `evals.run_evals`, `npm run typecheck`, `npm run build` in current final pass).
- **Decisions Pending User Input:** Confirm when Docker Desktop is running on Windows so we can run live `docker compose up --build` against `pgvector/pg16` and optionally test `AI_PROVIDER=gemini`.
- **Next Concrete Action:** Start Docker Desktop, run `docker compose up -d --build`, run Alembic migrations + `python -m app.seeds.seed_all`, execute a smoke test in browser UI, and record the 5-10 min demo walkthrough.

---

## Current Project State
- Workspace: `vendraflow/ (repo root)`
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
- [prd.md](prd.md)
- [architecture.md](architecture.md)
- [registry.md](registry.md)
- [rule.md](rule.md)
- [design.md](design.md)
- [task.md](task.md)
- [memory.md](memory.md)
- [execution-timeline.md](plans/execution-timeline.md)
- [security-and-evals-matrix.md](audits/security-and-evals-matrix.md)
- [specs/README.md](specs/README.md)
- [architecture-diagram.mmd](../docs/architecture-diagram.mmd)
- [REPORT.md](../evals/REPORT.md)
- [README.md](../README.md)
- [ci.yml](../.github/workflows/ci.yml)

---

## Session Changelog
- **2026-12-06 (Turn 2):** Locked Option A stack, updated `execution-timeline.md`, `task.md`, and `memory.md` with pulled-forward seeding (`post-M1` & `post-M5`) and module-level Git push cadence.
- **2026-12-06/07 (`M0`-`M8`):** Completed `M0`-`M7` full-stack modules, `C8.1` synthetic seeder, `C8.2` 8-area automated pytest suite (`test_m8_completeness.py`), `C8.3` 17-scenario evaluation suite (`evals/run_evals.py`, `evals/results.json`, `evals/REPORT.md`), `docs/architecture-diagram.mmd`, `.github/workflows/ci.yml`, `README.md`, and sanitized local workstation paths from `docx/`. Live Docker `pgvector/pg16` verification awaits host Docker Desktop installation.
- **2026-12-07 (Auth Refresh Hardening):** Upgraded JWT auth to dual-secret signing (`JWT_SECRET` + `JWT_EXPIRES_IN=10m` for access tokens, `JWT_REFRESH_SECRET` + `JWT_REFRESH_EXPIRES_IN=7d` for refresh tokens with unique `jti`), added active-org verification on refresh, updated `.env.example` / `docker-compose.yml` / `logging.py`, and implemented single-flight `refreshSessionSingleFlight()` + automatic 401 retry + proactive background refresh in `frontend/src/lib/api-client.ts` and `frontend/src/lib/auth-context.tsx`.
- **2026-12-07 (Centralized Env & Constants Refactor):** Moved deployment/tunable settings (`LOG_LEVEL`, `BCRYPT_ROUNDS`, `AI_TEMPERATURE`, `KB_CHUNK_SIZE`, `KB_CHUNK_OVERLAP`, `SEED_DEMO_PASSWORD`, `NEXT_PUBLIC_*` UI/refresh timers) into `.env` / `.env.example` / `backend/app/core/config.py` / `frontend/src/lib/env.ts`; consolidated all static app constants (protocol headers, storage keys, routes, pagination defaults, pricing/scoring tables, role labels, demo accounts) into single files [constants.py](../backend/app/core/constants.py) and [constants.ts](../frontend/src/lib/constants.ts); added `effective_database_url` Postgres scheme normalization (`postgresql+psycopg://`).
- **2026-12-07 (Live Neon Postgres Fixes):** Replaced sync `PostgresSaver` usage in `backend/app/ai/graph.py` with cross-platform `AsyncCompatPostgresSaver` (`asyncio.to_thread` + `RLock` + `autocommit=True` + `prepare_threshold=0` + dropped-connection reconnect, avoiding Windows ProactorEventLoop `AsyncPostgresSaver` crash and fixing `NotImplementedError` on `aget_tuple`), added `pool_recycle=240` for cloud Postgres in `db/session.py`, and batched `seed_all.py` commits per phase with per-quotation/per-workflow idempotent recovery against Neon `IdleInTransactionSessionTimeout`.
