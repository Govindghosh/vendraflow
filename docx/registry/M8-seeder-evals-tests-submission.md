# Registry: M8 - Seeder, Automated Tests, 15+ Evals & Submission

**Last verified:** 2026-12-06 / C8.1 Seeder verified (`pytest` 22/22, `ruff` 0 errors)

## 1. Seeder (`[VERIFIED]`)
- [seed_all.py](file:///D:/DC-STUDIO/vendraflow/backend/app/seeds/seed_all.py) & [demo_users.py](file:///D:/DC-STUDIO/vendraflow/backend/app/seeds/demo_users.py): Idempotent CLI command (`python -m app.seeds.seed_all`) creating 3 orgs, 21 users (all 5 roles), 33 suppliers, 54 PRs, 33 synthetic quotations (PDF/MD/TXT, incl. 3 poisoned prompt-injection PDFs), 12 policy/contract/guideline docs chunked & embedded, 21 immutable POs, workflow runs (`paused_hitl` & recoverable `failed`), and AI telemetry logs.

## 2. Automated Test Suite (`[PLANNED]`)
- `backend/tests/test_isolation_rbac.py`: Cross-org SQL & pgvector isolation, 5-role RBAC matrix, tool permission denials.
- `backend/tests/test_pricing_and_schemas.py`: Deterministic Decimal math, weighted ranking changes, Pydantic schema validation.
- `backend/tests/test_prompt_injection.py`: Poisoned quotation sanitization, extraction isolation, deterministic score immunity.
- `backend/tests/test_workflow_recovery.py`: Async run, Stage-3 failure simulation, `POST /resume` skipping completed stages 1 & 2, HITL correction & PO finalization gate.

## 3. 15+ AI Evaluation Runner & Submission Artifacts (`[PLANNED]`)
- `evals/scenarios.json` & `evals/run_evals.py` -> generates `evals/results.json` & `evals/report.md` (17 scenarios).
- `.github/workflows/ci.yml`: Runs `pytest`, `ruff`/lint, and Next.js `tsc --noEmit` + `build`.
- `README.md` (<10 setup commands, demo logins, architecture Mermaid diagram, "Decisions" section), `.env.example`, `docker-compose.yml`, and Google Drive demo script.
