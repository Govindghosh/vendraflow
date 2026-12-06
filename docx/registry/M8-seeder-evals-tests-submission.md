# Registry: M8 - Seeder, Automated Tests, 15+ Evals & Submission

**Last verified:** 2026-12-07 / `M8` (`C8.1` + `C8.2` + `C8.3` verified; live Docker `pgvector/pg16` boot pending host Docker Desktop)

## 1. Seeder (`[VERIFIED]`)
- [seed_all.py](../../backend/app/seeds/seed_all.py) & [demo_users.py](../../backend/app/seeds/demo_users.py): Idempotent CLI command (`python -m app.seeds.seed_all`) creating 3 orgs, 21 users (all 5 roles), 33 suppliers, 54 PRs, 33 synthetic quotations (PDF/MD/TXT, incl. 3 poisoned prompt-injection PDFs), 12 policy/contract/guideline docs chunked & embedded, 21 immutable POs, workflow runs (`paused_hitl` & recoverable `failed`), and AI telemetry logs.

## 2. Automated Test Suite (`[VERIFIED]`)
- [test_m1_auth_rbac.py](../../backend/tests/test_m1_auth_rbac.py), [test_m4_docs_rag.py](../../backend/tests/test_m4_docs_rag.py), [test_m5_workflows.py](../../backend/tests/test_m5_workflows.py), [test_m6_hitl_po.py](../../backend/tests/test_m6_hitl_po.py), [test_m7_dashboard_observability.py](../../backend/tests/test_m7_dashboard_observability.py), [test_m8_seeder.py](../../backend/tests/test_m8_seeder.py), and [test_m8_completeness.py](../../backend/tests/test_m8_completeness.py):
  - Covers all 8 assignment test areas: (1) organization isolation (relational + vector retrieval + `X-Organization-Id` spoofing), (2) 5-role RBAC permissions, (3) structured extraction schema validation, (4) deterministic `Decimal` pricing & weighted scoring calculations, (5) end-to-end LangGraph workflow execution, (6) HITL approval requirements & separation of duties, (7) AI tool permissions & `human_confirmed=True` gate, and (8) failed Stage-3 workflow recovery via `POST /resume` skipping completed stages.

## 3. 17-Scenario AI Evaluation Suite & Submission Artifacts (`[VERIFIED]`)
- [scenarios.json](../../evals/scenarios.json) & [run_evals.py](../../evals/run_evals.py): Executable runner (`python -m evals.run_evals`) generating [results.json](../../evals/results.json) & [REPORT.md](../../evals/REPORT.md) (17/17 scenarios passing across extraction, poisoned prompt-injection defense, deterministic pricing/scoring, hybrid RAG with citations, RBAC/tool gating, HITL gate, and Stage-3 recovery).
- [architecture-diagram.mmd](../../docs/architecture-diagram.mmd): End-to-end Mermaid system diagram.
- [ci.yml](../../.github/workflows/ci.yml): GitHub Actions CI running backend `ruff check app tests`, `pytest -v`, `python -m evals.run_evals`, and frontend `npm run typecheck` + `npm run build`.
- [README.md](../../README.md): Submission guide (<10 commands, 5-role demo logins table, architecture diagram, `evals/REPORT.md` link, and Architecture & Product Decisions).
