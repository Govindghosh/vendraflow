# MC0.1.1 - Docker Compose, PostgreSQL + pgvector, and Environment Template

**Module:** M0-foundation-infra | **Chunk:** C0.1-repo-docker-env

## Lifecycle Specification
- **Infra / Compose (`docker-compose.yml`):**
  - `db`: `pgvector/pgvector:pg16`, port `5432:5432`, volume `pgdata`, init SQL enabling `CREATE EXTENSION IF NOT EXISTS vector;`, healthcheck `pg_isready`.
  - `backend`: builds `./backend`, port `8000:8000`, `depends_on: db (service_healthy)`, runs Alembic upgrade head then `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
  - `frontend`: builds `./frontend`, port `3000:3000`, `depends_on: backend`, env `NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1`.
- **Environment (`.env.example`):** Contains all keys defined in `docx/architecture.md` Section 4 with safe placeholder values (`AI_PROVIDER=mock` default for instant offline boot, `GEMINI_API_KEY=` blank).
- **Root `.gitignore`:** Ignores `.env`, `__pycache__`, `.venv`, `node_modules`, `.next`, `*.pyc`, local logs.

## Cross-Module Connections
- Provides database + vector engine + single-command local runtime for all modules.

## Verification Gate
- `docker compose config` validates cleanly.
- `docker compose up -d db` starts PostgreSQL 16 and `SELECT extname FROM pg_extension WHERE extname='vector';` returns `vector`.
