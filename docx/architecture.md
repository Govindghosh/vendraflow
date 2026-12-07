# VendraFlow - System Architecture and Directory Map

**Last Updated:** 2026-12-06  
**Recommended Primary Stack:** FastAPI (Python 3.12) + LangGraph + PostgreSQL 16 (`pgvector`) + Next.js (App Router, TypeScript, Tailwind CSS) + Gemini 2.5 Flash (with `AI_PROVIDER=mock` deterministic mode).  
*(Pending final confirmation from user vs Node.js/Express + TypeScript alternative before Phase 1 code starts.)*

---

## 1. End-to-End Request & Agent Lifecycle

```
[Next.js App Router UI (TypeScript + Tailwind)]
   |-- Typed Fetch Client + Auth/Tenant/Error Interceptor
   v
[FastAPI REST API (/api/v1/*)]
   |-- Request ID + Redacting Logger Middleware
   |-- JWT Auth & 5-Role RBAC Dependency + Tenant Context (organization_id)
   v
[Controllers / Routers]  --> Pydantic Request/Response DTO Validation
   v
[Domain Services]        --> Pure Business Logic + Deterministic Decimal Pricing/Scoring
   |                     --> Tenant-Guarded Repositories (mandatory WHERE organization_id = :org_id)
   |
   +--> [LangGraph Persistent Workflow Engine] (PostgresSaver + workflow_runs/workflow_steps)
   |       |-- Node 1: Document Extraction Agent (untrusted XML delimiter + strict Pydantic schema)
   |       |-- Node 2A (parallel): Policy Verification Agent (Tool: search_procurement_policies -> Hybrid RRF RAG)
   |       |-- Node 2B (parallel): Supplier Comparison Agent (Tool: lookup_authorized_suppliers + Deterministic Engine)
   |       |-- Node 3: Draft PO Tool Prep (Tool: prepare_draft_purchase_order, permission-checked)
   |       |-- Node 4: HITL Pause Gate (LangGraph interrupt() -> awaiting_hitl)
   |       '-- Node 5: Finalize Immutable PO (after Approver confirmation)
   v
[PostgreSQL 16 + pgvector]
   |-- Relational Domain Tables (orgs, users, suppliers, PRs, quotations, POs)
   |-- Vector + Full-Text Tables (knowledge_chunks: vector(768) + tsvector GIN)
   |-- Workflow State & LangGraph Checkpoints (workflow_runs, workflow_steps, checkpoints)
   '-- AI Observability & Security Audit (ai_execution_logs)
```

---

## 2. Technology Stack

| Layer | Choice | Rationale |
|---|---|---|
| Frontend | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, Lucide icons | Fast typed UI, server/client split, clean responsive enterprise layout |
| Backend API | FastAPI (Python 3.12), Pydantic v2, Uvicorn | Strict schema validation, native async, clean OpenAPI docs |
| AI Orchestration | LangGraph (`langgraph` + `langgraph-checkpoint-postgres`) | Native `PostgresSaver`, parallel branches, native `interrupt()` for HITL, stage resume |
| Database & Vector | PostgreSQL 16 + `pgvector` (`pgvector/pgvector:pg16`) + SQLAlchemy 2 + Alembic | Single container for relational data, hybrid search (`pgvector` + `tsvector`), and workflow checkpoints |
| Document Parsing | `pdfplumber` / `pypdf` + Markdown/TXT parser | Reliable extraction from PDF, TXT, and Markdown |
| LLM & Embeddings | Google Gemini (`gemini-2.5-flash` + fallback + `text-embedding-004`) & `AI_PROVIDER=mock` | Free-tier friendly, plus deterministic offline mock mode for CI and tests |
| Testing & Evals | `pytest`, `httpx`, custom `evals/run_evals.py` | Fast automated verification of isolation, RBAC, math, schemas, recovery, and 15+ AI evals |
| Infra | Docker Compose (3 services: `db`, `backend`, `frontend`) + GitHub Actions CI | Boots in under 3 commands locally |

---

## 3. Target Repository Directory Tree

```
vendraflow/
├── docx/                               # Active Brain (Single Source of Truth)
│   ├── prd.md
│   ├── architecture.md
│   ├── registry.md
│   ├── rule.md
│   ├── design.md
│   ├── task.md
│   ├── memory.md
│   ├── plans/
│   ├── specs/                          # Module -> Chunk -> Mini-Chunk lifecycle specs
│   ├── registry/                       # Per-module traceability matrices
│   └── audits/
├── backend/
│   ├── alembic/                        # DB migrations
│   ├── app/
│   │   ├── main.py                     # FastAPI entrypoint & middleware
│   │   ├── core/                       # Config (env), centralized constants, security/JWT, RBAC, logging, exceptions
│   │   ├── db/                         # Engine, Base, TenantRepository, session
│   │   ├── models/                     # SQLAlchemy models (orgs, users, suppliers, PRs, quotes, KB, workflows, POs, AI logs)
│   │   ├── schemas/                    # Pydantic DTOs (request, response, strict extraction schemas)
│   │   ├── repositories/               # Tenant-enforced data access per module
│   │   ├── services/                   # Business logic, deterministic pricing/scoring, hybrid RAG, PDF parser
│   │   ├── ai/                         # LLM gateway, redaction, prompt templates, injection sanitizer, tools, LangGraph graph
│   │   ├── api/v1/                     # Versioned FastAPI routers/controllers
│   │   └── seeds/                      # Idempotent CLI seeder + synthetic PDF/MD/TXT generator
│   ├── tests/                          # Unit & integration pytest suite
│   ├── Dockerfile
│   └── pyproject.toml / requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                        # Next.js App Router pages (/login, /dashboard, /purchase-requests, /suppliers, /knowledge-base, /workflows, /purchase-orders, /observability, /settings/team)
│   │   ├── components/                 # Reusable UI primitives, layout shell, workflow stage viewer, HITL editor
│   │   ├── lib/                        # Typed API client + interceptors, env loader, centralized constants, auth context, formatters
│   │   └── types/                      # Shared TypeScript interfaces matching backend DTOs
│   ├── Dockerfile
│   └── package.json
├── evals/
│   ├── scenarios.json                  # 15+ structured AI evaluation scenarios
│   ├── run_evals.py                    # Evaluation runner (outputs report.md & results.json)
│   ├── report.md
│   └── results.json
├── .github/workflows/ci.yml            # Automated test + lint CI
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 4. Environment & Configuration Registry

No real credentials are ever committed; `.env.example` documents all keys:

| Env Key | Consumed By | Purpose |
|---|---|---|
| `DATABASE_URL` | `backend/app/core/config.py`, `db/session.py`, `alembic` | Postgres connection string (auto-normalizes `postgres://` and `postgresql://` to `postgresql+psycopg://`) |
| `LOG_LEVEL` | `backend/app/main.py`, `logging.py` | Root JSON logger level (default `INFO`) |
| `JWT_SECRET` | `backend/app/core/security.py` | HMAC signing key for short-lived access tokens |
| `JWT_EXPIRES_IN` | `backend/app/core/config.py`, `security.py` | Access token TTL (`10m` default; parses `s`/`m`/`h`/`d`) |
| `JWT_REFRESH_SECRET` | `backend/app/core/security.py` | Dedicated HMAC signing key for long-lived refresh tokens |
| `JWT_REFRESH_EXPIRES_IN` | `backend/app/core/config.py`, `security.py` | Refresh token TTL (`7d` default) |
| `JWT_ALGORITHM` | `backend/app/core/security.py` | Default `HS256` |
| `BCRYPT_ROUNDS` | `backend/app/core/security.py` | Default `10` |
| `AI_PROVIDER` | `backend/app/ai/gateway.py` | `gemini` or `mock` (deterministic offline test/eval mode) |
| `GEMINI_API_KEY` | `backend/app/ai/gateway.py` | Google Gemini API key (optional when `AI_PROVIDER=mock`) |
| `GEMINI_PRIMARY_MODEL` | `backend/app/ai/gateway.py` | Default `gemini-2.5-flash` |
| `GEMINI_FALLBACK_MODEL` | `backend/app/ai/gateway.py` | Default `gemini-2.0-flash` |
| `GEMINI_EMBEDDING_MODEL` | `backend/app/ai/gateway.py` | Default `text-embedding-004` (768-dim) |
| `AI_REQUEST_TIMEOUT_SECONDS` | `backend/app/ai/gateway.py` | Default `30` |
| `AI_MAX_RETRIES` | `backend/app/ai/gateway.py` | Default `3` |
| `AI_TEMPERATURE` | `backend/app/ai/gateway.py` | Default `0.1` |
| `MAX_UPLOAD_SIZE_MB` | `backend/app/services/doc_parser.py` | Default `10` |
| `KB_CHUNK_SIZE` / `KB_CHUNK_OVERLAP` | `backend/app/services/kb_service.py` | Default `600` / `80` characters |
| `SEED_DEMO_PASSWORD` | `backend/app/seeds/demo_users.py` | Default seeded account password (`VendraDemo!2026`) |
| `NEXT_PUBLIC_API_URL` | `frontend/src/lib/env.ts` | Backend base URL (`http://localhost:8000/api/v1`) |
| `NEXT_PUBLIC_APP_NAME` / `NEXT_PUBLIC_APP_SHORT_CODE` | `frontend/src/lib/env.ts`, `AppShell.tsx` | Brand display name & icon badge (`VendraFlow` / `VF`) |
| `NEXT_PUBLIC_TOKEN_EXPIRE_SKEW_SECONDS` / `_REFRESH_BUFFER_SECONDS` / `_VISIBILITY_BUFFER_SECONDS` | `frontend/src/lib/env.ts`, `api-client.ts`, `auth-context.tsx` | Client refresh timing buffers (`15s` / `45s` / `60s`) |
| `NEXT_PUBLIC_ENABLE_DEMO_LOGIN` / `NEXT_PUBLIC_DEMO_PASSWORD` | `frontend/src/lib/env.ts`, `login/page.tsx` | Demo role switcher configuration |

---

## 5. Background Execution, Checkpointing, and Deployment Topology

- **Local Docker Compose Topology:**
  1. `db` (`pgvector/pgvector:pg16`) on port `5432`, persistent volume `pgdata`, initialized with `CREATE EXTENSION IF NOT EXISTS vector;`.
  2. `backend` (FastAPI + Uvicorn) on port `8000`, runs Alembic migrations on startup (or via entrypoint) and exposes `/api/v1/health`.
  3. `frontend` (Next.js) on port `3000`, communicates with `backend` via `NEXT_PUBLIC_API_URL`.
- **Async Workflow Execution:** FastAPI `BackgroundTasks` (backed by DB `workflow_runs` + LangGraph `PostgresSaver`) executes multi-agent runs asynchronously without requiring an extra Redis/Celery container, keeping Docker boot under 3 commands while preserving full stage-level persistence and resume capability.
