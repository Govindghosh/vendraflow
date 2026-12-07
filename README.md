# VendraFlow

**Multi-Tenant AI Procurement & Supplier Intelligence Platform**

VendraFlow automates enterprise purchase request lifecycles, supplier quotation parsing (PDF, TXT, Markdown), organizational policy verification via hybrid RAG, and multi-criteria supplier comparison while preserving deterministic financial math, strict multi-tenant isolation, 4-layer prompt-injection defense, and mandatory Human-in-the-Loop (HITL) approval before issuing immutable Purchase Orders.

---

## Setup in Under 10 Commands

```bash
# 1. Clone repository
git clone https://github.com/Govindghosh/vendraflow.git && cd vendraflow

# 2. Copy environment templates (optional: defaults run offline with AI_PROVIDER=mock)
cp .env.example .env && cp backend/.env.example backend/.env && cp frontend/.env.example frontend/.env.local

# 3. Boot PostgreSQL 16 (pgvector), FastAPI backend, and Next.js frontend
docker compose up --build -d

# 4. Run database migrations (enables pgvector + creates all tables)
docker compose exec backend alembic upgrade head

# 5. Seed 3 orgs, 21 users, 33 suppliers, 54 PRs, 33 quotes (incl. poisoned PDF), 12 policies, 21 POs
docker compose exec backend python -m app.seeds.seed_all

# 6. Run automated tests (27 tests) and 17-scenario AI evaluation suite
docker compose exec backend pytest -v && docker compose exec backend python -m evals.run_evals
```

- **Web App:** `http://localhost:3000` (includes a 1-click **Quick Demo Role Switcher** on `/login`)
- **Backend OpenAPI Docs:** `http://localhost:8000/docs`
- **Live Gemini Mode (Optional):** Set `AI_PROVIDER=gemini` and `GEMINI_API_KEY=<your-free-tier-key>` in `backend/.env` and restart `backend`.

---

## Demo Test Logins (All 5 Roles)

Shared password for all seeded demo accounts: **`VendraDemo!2026`**

| Role | Organization | Email | Key Permissions |
|---|---|---|---|
| `super_admin` | Global (`X-Organization-Id` switcher) | `superadmin@vendraflow.demo` | Cross-org admin, global/scoped KPIs, org creation |
| `org_admin` | Apex Manufacturing Corp | `admin@apex.demo` | Org team management, full org procurement & approvals |
| `procurement_manager` | Apex Manufacturing Corp | `manager@apex.demo` | Suppliers, PR review, KB uploads, AI workflows, HITL corrections |
| `approver` | Apex Manufacturing Corp | `approver@apex.demo` | Final HITL approval/rejection, immutable PO issuance |
| `employee` | Apex Manufacturing Corp | `employee@apex.demo` | Create/submit own PRs, upload supporting docs/quotes |
| `org_admin` (Tenant 2) | Nova Industrial Systems | `admin@nova.demo` | Isolated to Nova Industrial (proves zero cross-org leakage) |
| `procurement_manager` (Tenant 2) | Nova Industrial Systems | `manager@nova.demo` | Isolated to Nova Industrial KB & suppliers |
| `procurement_manager` (Tenant 3) | Vertex Robotics Ltd | `manager@vertex.demo` | Isolated to Vertex Robotics |

---

## Architecture Overview

Source diagram: [docs/architecture-diagram.mmd](docs/architecture-diagram.mmd)

```mermaid
flowchart LR
    UI["Next.js 15 App Router UI (TypeScript + Tailwind)"]
    API["FastAPI REST API (/api/v1/*)"]
    AUTH["JWT Auth + 5-Role RBAC + Tenant Guard (organization_id)"]
    SANITIZER["4-Layer Prompt-Injection Defense (Untrusted XML + Scanner + Strict Schema)"]
    ORCH["LangGraph Persistent Workflow (PostgresSaver + workflow_runs/steps)"]
    A1["Agent 1: Document Extraction (Zero Tools)"]
    A2["Agent 2A: Policy Verification (Parallel)"]
    A3["Agent 2B: Supplier Comparison (Parallel)"]
    TOOLS["3 Permission-Checked Tools (Suppliers, Policy RAG, Draft PO)"]
    MATH["Deterministic Decimal Pricing & Weighted Scorer"]
    RAG["Hybrid RRF Retrieval (pgvector Cosine + Postgres tsvector)"]
    HITL["HITL Gate: LangGraph interrupt() (Edit, Approve, Reject)"]
    RESUME["Failed-Stage Resume (Skip Completed Steps)"]
    PO["Immutable Purchase Order Snapshot"]
    OBS["Redacted AI Observability (ai_execution_logs)"]
    DB[("PostgreSQL 16 + pgvector")]

    UI -->|Typed Fetch + JWT| API
    API --> AUTH
    AUTH --> SANITIZER
    AUTH --> ORCH
    SANITIZER --> A1
    ORCH --> A1
    A1 --> A2
    A1 --> A3
    A2 --> TOOLS
    A3 --> TOOLS
    TOOLS --> RAG
    TOOLS --> MATH
    RAG -->|WHERE organization_id = $1| DB
    A2 --> HITL
    A3 --> HITL
    MATH --> HITL
    ORCH <-->|Checkpoints & Step State| DB
    ORCH --> RESUME
    RESUME --> ORCH
    HITL -->|Approver Sign-Off| PO
    PO --> DB
    ORCH --> OBS
    OBS --> DB
```

### Core Capabilities Implemented
1. **Multi-Tenancy & 5-Role RBAC:** JWT-bound `organization_id` enforced at `TenantRepository` and SQL layers; `X-Organization-Id` spoofing by non-`super_admin` roles is explicitly rejected (`403 TENANT_ISOLATION_VIOLATION`).
2. **4-Layer Prompt-Injection Defense:** Quotation documents are pre-scanned for instruction-override signatures, wrapped in `<untrusted_quotation_document>` tags, parsed strictly into numeric/text Pydantic schemas (zero recommendation or tool fields), and ranked solely by deterministic Python `Decimal` math.
3. **Hybrid RAG with Mandatory Citations:** Combines `pgvector` cosine similarity and PostgreSQL `tsvector` full-text search via Reciprocal Rank Fusion (RRF), strictly filtered by `organization_id`, returning verified document/section/page citations.
4. **Parallel Resumable LangGraph Workflows & HITL:** `document_extraction` fans out concurrently to `policy_verification` and `supplier_comparison`, persists per-stage outputs and attempt counts in `workflow_runs` / `workflow_steps`, pauses at `interrupt()`, supports failed-stage resume without re-running completed stages, and supports live weight sliders + inline HITL price corrections before issuing immutable Purchase Order snapshots.
5. **Redacted AI Observability:** Records model, fallback flag, prompt version, tokens, estimated USD cost, latency, sanitized tool call metadata, and injection flags in `ai_execution_logs` without exposing raw document text.

---

## AI Evaluation & Automated Testing

- **AI Evaluation Suite (17 Scenarios):** See [evals/REPORT.md](evals/REPORT.md) and [evals/results.json](evals/results.json) (`17 / 17 PASSED` covering extraction accuracy, missing fields, deterministic math, weight sensitivity, RAG citations, prompt-injection defense, cross-org isolation, tool RBAC, Stage-2A failure recovery, HITL corrections, and model fallback).
- **Automated Test Suite (`pytest -v`):** `27 / 27 PASSED` covering isolation, 5-role RBAC, extraction validation, Decimal pricing/scoring, prompt injection, workflows, HITL gate, seeder idempotency, and dashboard/observability.

---

## Decisions (What Was Chosen, What Was Skipped, and Why)

| Area | Decision | What Was Skipped & Why |
|---|---|---|
| **Backend & Orchestration** | **FastAPI (Python 3.12) + LangGraph** | Skipped Node.js/Express because Python + LangGraph gives native `PostgresSaver`, `interrupt()` HITL pauses, Pydantic v2 strict structured outputs, `Decimal` financial math, and `pdfplumber`/`pypdf` PDF parsing in one cohesive stack. |
| **Database & Vector Store** | **Single PostgreSQL 16 + `pgvector` container** | Skipped running a separate Qdrant/Pinecone container and Redis/Celery broker so reviewers can boot everything reliably in one `docker compose up` command while guaranteeing atomic transactional `WHERE organization_id = $1` filtering across relational rows, vectors, and `tsvector` FTS. |
| **LLM Strategy** | **Gemini 2.5 Flash + Fallback (`gemini-2.0-flash`) + `AI_PROVIDER=mock`** | Skipped hard-requiring paid API keys for local evaluation; reviewers and CI can run deterministic offline tests/evals immediately with `AI_PROVIDER=mock`, or flip to live Gemini free-tier via one env var. |
| **Financial & Scoring Math** | **Pure Python `decimal.Decimal` engine** | Never delegated arithmetic or vendor ranking to the LLM, preventing floating-point drift and guaranteeing immunity to prompt-injection attacks inside vendor quotes. |
| **Observability** | **Built-in `ai_execution_logs` + `/observability` Inspector** | Skipped external SaaS telemetry (Langfuse Cloud / Datadog) to avoid external account dependencies and keep zero-secret local boot. |
| **Enterprise Integrations** | **Simulated audit trails & printable PO snapshot view** | Skipped live SAP/ERP webhooks, SMTP email delivery, and live FX feeds to prioritize rock-solid core procurement, security, and HITL workflows within the assignment window. |
