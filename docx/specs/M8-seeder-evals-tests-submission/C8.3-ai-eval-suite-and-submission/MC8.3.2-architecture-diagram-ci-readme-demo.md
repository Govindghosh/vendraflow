# MC8.3.2 - Architecture Diagram, CI Workflow, README & Demo Walkthrough Script

**Module:** M8-seeder-evals-tests-submission | **Chunk:** C8.3-ai-eval-suite-and-submission

## Lifecycle Specification
- **CI Workflow (`.github/workflows/ci.yml`):** Runs backend `pytest` + lint and frontend `npm run typecheck` + `npm run build` on push/PR.
- **Architecture Diagram (`docx/architecture-diagram.mmd` & embedded in `README.md`):** Shows Next.js UI, FastAPI RBAC/Tenant Guard, LangGraph 3-Agent Orchestrator (`Extraction`, parallel `Comparison` + `Policy RAG`), 3 Permission-Checked Tools, Deterministic Engine, Postgres + pgvector + PostgresSaver, HITL interrupt gate, and AI Observability.
- **Root `README.md`:**
  - Setup in `< 10` commands (`git clone`, `cp .env.example .env`, `docker compose up --build -d`, `docker compose exec backend python -m app.seeds.seed_all`, open `http://localhost:3000`).
  - Demo logins table for all 5 roles across seeded orgs.
  - Architecture overview + Mermaid diagram.
  - **"Decisions" section:** What we chose (FastAPI + LangGraph `PostgresSaver`, single Postgres+pgvector container, deterministic Decimal engine, `AI_PROVIDER=mock`), what we skipped (live ERP webhooks, Redis/Celery extra broker, FX live feed), and why.
- **Demo Video Checklist (5-10 min Google Drive recording):**
  1. Login & Demo Role Switcher + Multi-tenant isolation proof
  2. Executive Dashboard KPIs
  3. PR -> Quotation upload (including **Poisoned Quotation Prompt Injection Defense**)
  4. Parallel LangGraph workflow + Policy RAG citations + Weight sliders
  5. Failed-stage recovery (`Resume Failed Stage`)
  6. HITL correction & approval -> Immutable PO snapshot
  7. AI Observability logs & Architecture walkthrough.

## Verification Gate
- Clean-clone `docker compose up --build` boots cleanly, all seeded credentials log in, and all submission checklist items are verified.
