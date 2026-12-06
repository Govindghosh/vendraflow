# VendraFlow - Persistent Memory (Active Brain)

## Resume Point
- **Current Task & Status:** `M6` (HITL Review/Corrections + Immutable POs), `M7` (Executive Dashboard + AI Observability), and `C8.1` (Full Synthetic Seeder) COMPLETE and verified (`pytest` 22/22 passed, `ruff` 0 errors, Next.js `tsc --noEmit` & `next build` passed across 14 routes).
- **Layers Completed:**
  - `M0`-`M5`, `M6` (`hitl_reviews`, `purchase_orders`, `po_line_items`, `/workflows`, `/workflows/[id]` HITL studio + weight sliders + stage resume, `/purchase-orders`, `/purchase-orders/[id]` printable snapshot), `M7` (`/dashboard/summary` 10 KPIs, `/observability/logs` redacted trace table, `/dashboard`, `/observability`), `C8.1` (`seed_all.py`: 3 orgs, 21 users, 33 suppliers, 54 PRs, 33 quotations incl. 3 poisoned PDFs, 12 KB policy docs, 21 immutable POs, workflow runs & AI logs).
- **Layers Remaining:**
  - Live Docker `pgvector/pg16` + Alembic `0001`-`0007` + `seed_all` boot verification (once Docker Desktop is running on host)
  - `M8` (`C8.2` consolidated/verified test suite, `C8.3` 17-scenario AI evaluation runner -> `evals/results.json` & `evals/report.md`, Mermaid architecture diagram, GitHub Actions CI, `<10` command `README.md`, clean local-path scrub in `docx/`, and 5-10 min demo recording).
- **Broken Build / Test State:** None on host Python/Node checks.
- **Decisions Pending User Input:** Confirm when Docker Desktop is running so we can boot `docker compose up --build` and run live `pgvector/pg16` + Gemini verification.
- **Next Concrete Action:** Run `M8` (`evals/scenarios.json`, `evals/run_evals.py` -> `report.md`/`results.json`, `.github/workflows/ci.yml`, architecture diagram, `README.md`, and `docx/` path cleanup), plus live Docker verification once Docker Desktop is up.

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
