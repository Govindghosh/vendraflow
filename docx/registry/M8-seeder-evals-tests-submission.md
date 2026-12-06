# Registry: M8 - Seeder, Automated Tests, 15+ Evals & Submission

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Seeder (`[PLANNED]`)
- `backend/app/seeds/seed_all.py`: Idempotent CLI command (`python -m app.seeds.seed_all`) creating:
  - 3 organizations (`Apex Manufacturing`, `Nova Industrial`, `Vertex Robotics`)
  - 21 users covering all 5 roles across orgs (with documented demo credentials)
  - 30+ suppliers with realistic profiles, categories, ratings, payment terms
  - 50+ purchase requests across all lifecycle statuses
  - 30+ synthetic quotation files (PDF, TXT, MD) including >=1 poisoned prompt-injection quotation
  - 10+ policy/contract/guideline documents chunked & embedded in `knowledge_chunks`
  - 20+ purchase orders with immutable snapshots across statuses

## 2. Automated Test Suite (`[PLANNED]`)
- `backend/tests/test_isolation_rbac.py`: Cross-org SQL & pgvector isolation, 5-role RBAC matrix, tool permission denials.
- `backend/tests/test_pricing_and_schemas.py`: Deterministic Decimal math, weighted ranking changes, Pydantic schema validation.
- `backend/tests/test_prompt_injection.py`: Poisoned quotation sanitization, extraction isolation, deterministic score immunity.
- `backend/tests/test_workflow_recovery.py`: Async run, Stage-3 failure simulation, `POST /resume` skipping completed stages 1 & 2, HITL correction & PO finalization gate.

## 3. 15+ AI Evaluation Runner & Submission Artifacts (`[PLANNED]`)
- `evals/scenarios.json` & `evals/run_evals.py` -> generates `evals/results.json` & `evals/report.md` (17 scenarios).
- `.github/workflows/ci.yml`: Runs `pytest`, `ruff`/lint, and Next.js `tsc --noEmit` + `build`.
- `README.md` (<10 setup commands, demo logins, architecture Mermaid diagram, "Decisions" section), `.env.example`, `docker-compose.yml`, and Google Drive demo script.
