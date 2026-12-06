# VendraFlow - Phased Master Tracker (Modules, Chunks & Mini-Chunks)

**Deadline:** Monday, 7 December 2026, 6:00 PM IST  
**Locked Stack:** Option A — FastAPI + LangGraph (Python) + PostgreSQL 16 (`pgvector`) + Next.js TypeScript  
**Status Legend:** `[ ]` pending | `[-]` in progress | `[x]` done  
**Execution Cadence:** Execute full modules cleanly with verification gates, committing & pushing to `origin main` after each module. Seeding is pulled forward: Demo Orgs+Users after `M1`, Full Synthetic Seeder after `M5`.

---

## Linked Sub-Plans & Specs Registry
- Execution Timeline: [execution-timeline.md](file:///D:/DC-STUDIO/vendraflow/docx/plans/execution-timeline.md)
- Security & 17-Scenario Eval Matrix: [security-and-evals-matrix.md](file:///D:/DC-STUDIO/vendraflow/docx/audits/security-and-evals-matrix.md)
- Specs Execution Guide: [specs/README.md](file:///D:/DC-STUDIO/vendraflow/docx/specs/README.md)

---

## Phase 0 - Blueprint, Stack Lock & Repo Hygiene
- [x] Read all 12 assignment screenshots from `imageschat` and delete local `imageschat` folder
- [x] Create `docx/` Single Source of Truth (7 foundational files + timeline + audits + 9 module registries + 40 mini-chunk specs)
- [x] Backend stack locked: Option A (`FastAPI + LangGraph Python + PostgreSQL/pgvector + Next.js TypeScript`)
- [x] Initialize strict `.gitignore`, `.env.example`, and Git repo (`main` -> `origin`)

---

## Phase 1 - M0: Foundation, Docker, DB Core & AI Gateway
- **C0.1 Repo, Docker & App Skeletons**
  - [x] `MC0.1.1` Strict `.gitignore`, `docker-compose.yml` (`pgvector/pgvector:pg16`, backend, frontend), `.env.example` -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M0-foundation-infra/C0.1-repo-docker-env/MC0.1.1-docker-compose-postgres-pgvector.md)
  - [x] `MC0.1.2` FastAPI app skeleton, config, redacting JSON logger, unified error envelope, `/api/v1/health` -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M0-foundation-infra/C0.1-repo-docker-env/MC0.1.2-backend-app-skeleton-config.md)
  - [x] `MC0.1.3` Next.js App Router + Tailwind theme + `AppShell` + typed `api-client.ts` -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M0-foundation-infra/C0.1-repo-docker-env/MC0.1.3-frontend-app-skeleton-theme.md)
- **C0.2 Database Core & Tenant Guard**
  - [x] `MC0.2.1` SQLAlchemy 2.0 base mixins + Alembic `pgvector` extension migration -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M0-foundation-infra/C0.2-database-core-migrations/MC0.2.1-sqlalchemy-alembic-base-extensions.md)
  - [x] `MC0.2.2` `TenantRepository` mandatory `organization_id` guard + isolation unit test -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M0-foundation-infra/C0.2-database-core-migrations/MC0.2.2-tenant-repository-guard.md)
- **C0.3 AI Provider & Observability Core**
  - [x] `MC0.3.1` `LLMGateway` (`gemini` + `mock`), timeout, retries, 429 backoff, model fallback -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M0-foundation-infra/C0.3-ai-provider-observability-core/MC0.3.1-llm-gateway-timeout-retry-fallback.md)
  - [x] `MC0.3.2` `ai_execution_logs` DB model + cost calc + secret/document redaction filter -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M0-foundation-infra/C0.3-ai-provider-observability-core/MC0.3.2-ai-execution-logs-redaction.md)

---

## Phase 2 - M1: Multi-Tenant Auth, 5-Role RBAC & Demo Users Seed
- **C1.1 Organizations, Users & JWT Auth**
  - [x] `MC1.1.1` `organizations` & `users` DB models + 5-role enum + bcrypt security -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M1-auth-tenancy-rbac/C1.1-orgs-users-schema-auth/MC1.1.1-organizations-users-models.md)
  - [x] `MC1.1.2` Auth service, DTOs, routes (`/login`, `/refresh`, `/me`, `/logout`) + client auth -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M1-auth-tenancy-rbac/C1.1-orgs-users-schema-auth/MC1.1.2-jwt-login-refresh-me-endpoints.md)
- **C1.2 RBAC Middleware & Admin CRUD**
  - [x] `MC1.2.1` `require_roles` + `get_current_tenant` strict JWT org lock -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M1-auth-tenancy-rbac/C1.2-rbac-middleware-admin-crud/MC1.2.1-rbac-dependency-matrix.md)
  - [x] `MC1.2.2` Organizations & Users management endpoints + client API -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M1-auth-tenancy-rbac/C1.2-rbac-middleware-admin-crud/MC1.2.2-org-user-management-api.md)
- **C1.3 Auth & Admin UI + Demo Orgs/Users Seed (Pulled Forward)**
  - [x] `MC1.3.1` `/login` page + Quick Demo Role Switcher + route guard -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M1-auth-tenancy-rbac/C1.3-auth-ui-role-switcher/MC1.3.1-login-page-demo-role-switcher.md)
  - [x] `MC1.3.2` `/settings/team` Org & Team admin UI -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M1-auth-tenancy-rbac/C1.3-auth-ui-role-switcher/MC1.3.2-org-users-admin-page.md)
  - [x] `SEED-1` Seed 3 orgs + 21 users across all 5 roles immediately after M1 for live auth/UI testing

---

## Phase 3 - M2 & M3: Suppliers & Purchase Request Lifecycle
- **C2.1 & C2.2 Supplier Management**
  - [x] `MC2.1.1` `suppliers` DB model + DTOs -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M2-suppliers/C2.1-supplier-schema-crud/MC2.1.1-supplier-models-catalog.md)
  - [x] `MC2.1.2` Supplier repository, search/filter service, routes & client API -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M2-suppliers/C2.1-supplier-schema-crud/MC2.1.2-supplier-service-routes.md)
  - [x] `MC2.2.1` `/suppliers` directory page + search/filters + add/edit modal -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M2-suppliers/C2.2-supplier-ui-directory-detail/MC2.2.1-suppliers-directory-page.md)
  - [x] `MC2.2.2` `/suppliers/[id]` profile page + side-by-side comparison drawer -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M2-suppliers/C2.2-supplier-ui-directory-detail/MC2.2.2-supplier-profile-comparison-drawer.md)
- **C3.1 & C3.2 Purchase Request Lifecycle**
  - [x] `MC3.1.1` `purchase_requests`, `pr_line_items`, `pr_status_history` models -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M3-purchase-requests/C3.1-pr-schema-state-machine/MC3.1.1-pr-and-line-items-models.md)
  - [x] `MC3.1.2` PR state machine service, RBAC routes & client API -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M3-purchase-requests/C3.1-pr-schema-state-machine/MC3.1.2-pr-crud-state-transitions.md)
  - [x] `MC3.2.1` `/purchase-requests` list + `/purchase-requests/new` multi-item builder -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M3-purchase-requests/C3.2-pr-ui-list-create-detail/MC3.2.1-pr-list-and-create-form.md)
  - [x] `MC3.2.2` `/purchase-requests/[id]` lifecycle workspace hub -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M3-purchase-requests/C3.2-pr-ui-list-create-detail/MC3.2.2-pr-detail-lifecycle-page.md)

---

## Phase 4 - M4 & M5: AI Document Processing, Hybrid RAG, Deterministic Engine & LangGraph
- **C4.1 & C4.2 Document Extraction & Hybrid RAG**
  - [ ] `MC4.1.1` `supplier_quotations` & `quotation_line_items` models + PDF/TXT/MD parser -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M4-documents-and-rag/C4.1-quotation-upload-extraction/MC4.1.1-quotation-models-and-file-parser.md)
  - [ ] `MC4.1.2` Prompt injection sanitizer (`<untrusted_quotation_document>`) + strict Pydantic extraction agent -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M4-documents-and-rag/C4.1-quotation-upload-extraction/MC4.1.2-prompt-injection-sanitizer-and-schema-guard.md)
  - [ ] `MC4.1.3` Quotation upload routes + UI panel in `/purchase-requests/[id]` with security alert banner -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M4-documents-and-rag/C4.1-quotation-upload-extraction/MC4.1.3-quotation-upload-endpoints-and-ui.md)
  - [ ] `MC4.2.1` `knowledge_documents` & `knowledge_chunks` (`vector(768)` + `tsvector` GIN) -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M4-documents-and-rag/C4.2-knowledge-base-hybrid-rag/MC4.2.1-kb-documents-chunks-pgvector-tsvector.md)
  - [ ] `MC4.2.2` Policy upload, chunking, batch embedding & CRUD routes -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M4-documents-and-rag/C4.2-knowledge-base-hybrid-rag/MC4.2.2-kb-ingestion-chunking-embedding-service.md)
  - [ ] `MC4.2.3` Tenant-isolated Hybrid RRF search + mandatory citations + `/knowledge-base` UI -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M4-documents-and-rag/C4.2-knowledge-base-hybrid-rag/MC4.2.3-hybrid-rag-retrieval-with-citations.md)
- **C5.1, C5.2 & C5.3 Deterministic Engine, Tools & LangGraph Workflow**
  - [ ] `MC5.1.1` Pure `Decimal` financial calculator (line totals, taxes, grand total, budget variance, savings) -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M5-deterministic-engine-and-agents/C5.1-deterministic-pricing-scoring-engine/MC5.1.1-deterministic-financial-calculator.md)
  - [ ] `MC5.1.2` Configurable 5-criteria weighted supplier scorer -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M5-deterministic-engine-and-agents/C5.1-deterministic-pricing-scoring-engine/MC5.1.2-configurable-weighted-scorer.md)
  - [ ] `MC5.2.1` Tool registry, Pydantic input validation, RBAC guard & confirmation gate -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M5-deterministic-engine-and-agents/C5.2-permission-checked-ai-tools/MC5.2.1-tool-registry-and-rbac-guard.md)
  - [ ] `MC5.2.2` 3 Core Tools (`lookup_authorized_suppliers`, `search_procurement_policies`, `prepare_draft_purchase_order`) -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M5-deterministic-engine-and-agents/C5.2-permission-checked-ai-tools/MC5.2.2-three-core-tools.md)
  - [ ] `MC5.3.1` `workflow_runs`, `workflow_steps` tables + `PostgresSaver` setup -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M5-deterministic-engine-and-agents/C5.3-langgraph-orchestration-and-persistence/MC5.3.1-workflow-runs-steps-tables-and-checkpointer.md)
  - [ ] `MC5.3.2` 3-Agent parallel LangGraph StateGraph + HITL `interrupt()` -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M5-deterministic-engine-and-agents/C5.3-langgraph-orchestration-and-persistence/MC5.3.2-three-agents-parallel-graph.md)
  - [ ] `MC5.3.3` Async execution, `/run`, `/resume` (skipping completed stages), `/recalculate` -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M5-deterministic-engine-and-agents/C5.3-langgraph-orchestration-and-persistence/MC5.3.3-async-execution-and-stage-resume.md)

---

## Phase 5 - Full Synthetic Seeder (Pulled Forward), M6 (HITL & POs) & M7 (Dashboard & Observability)
- **C8.1 Full Synthetic Seeder (Executed right after M5)**
  - [ ] `MC8.1.1` Idempotent relational seeder (30+ suppliers, 50+ PRs, 20+ POs, workflow runs) -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M8-seeder-evals-tests-submission/C8.1-comprehensive-seeder/MC8.1.1-relational-seeder.md)
  - [ ] `MC8.1.2` Synthetic 30+ PDF/MD/TXT quotations (incl. poisoned prompt-injection quote) + 10+ policy docs in KB -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M8-seeder-evals-tests-submission/C8.1-comprehensive-seeder/MC8.1.2-synthetic-docs-poisoned-quote-and-kb-seeder.md)
- **C6.1 & C6.2 HITL Approval & Immutable Purchase Orders**
  - [ ] `MC6.1.1` `hitl_reviews` model + `/hitl-decision` (approve/reject/correct & recalculate) -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M6-hitl-and-purchase-orders/C6.1-hitl-approval-corrections/MC6.1.1-hitl-decision-service-and-routes.md)
  - [ ] `MC6.1.2` `/workflows` & `/workflows/[id]` stage inspector, weight sliders, resume button & HITL editor UI -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M6-hitl-and-purchase-orders/C6.1-hitl-approval-corrections/MC6.1.2-workflow-inspector-and-hitl-ui.md)
  - [ ] `MC6.2.1` `purchase_orders` & `po_line_items` + immutable snapshot finalization service -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M6-hitl-and-purchase-orders/C6.2-immutable-purchase-orders/MC6.2.1-po-models-and-generation-service.md)
  - [ ] `MC6.2.2` `/purchase-orders` & `/purchase-orders/[id]` printable snapshot UI -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M6-hitl-and-purchase-orders/C6.2-immutable-purchase-orders/MC6.2.2-po-directory-and-printable-detail-ui.md)
- **C7.1 & C7.2 Executive Dashboard & AI Observability**
  - [ ] `MC7.1.1` `/dashboard/summary` & `/observability/logs` aggregation APIs -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M7-executive-dashboard-and-observability/C7.1-dashboard-and-ai-metrics-api/MC7.1.1-executive-metrics-aggregation-service.md)
  - [ ] `MC7.2.1` `/dashboard` Executive KPI & chart page -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M7-executive-dashboard-and-observability/C7.2-dashboard-and-observability-ui/MC7.2.1-executive-dashboard-page.md)
  - [ ] `MC7.2.2` `/observability` AI trace, token/cost/latency & security audit page -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M7-executive-dashboard-and-observability/C7.2-dashboard-and-observability-ui/MC7.2.2-ai-observability-inspector-page.md)

---

## Phase 6 - M8: Automated Tests, 17 AI Evals, CI & Submission
- **C8.2 Automated Test Suite**
  - [ ] `MC8.2.1` Isolation, 5-role RBAC & tool permission tests -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M8-seeder-evals-tests-submission/C8.2-automated-test-suite/MC8.2.1-isolation-and-rbac-tests.md)
  - [ ] `MC8.2.2` Math, schema validation, prompt injection & Stage-3 workflow recovery tests -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M8-seeder-evals-tests-submission/C8.2-automated-test-suite/MC8.2.2-math-schema-workflow-recovery-tests.md)
- **C8.3 AI Evals & Submission Artifacts**
  - [ ] `MC8.3.1` `evals/run_evals.py` executing 17 scenarios -> `results.json` & `report.md` -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M8-seeder-evals-tests-submission/C8.3-ai-eval-suite-and-submission/MC8.3.1-15-scenario-eval-runner-and-report.md)
  - [ ] `MC8.3.2` Mermaid architecture diagram, GitHub Actions CI, `README.md`, fresh Docker boot & 5-10 min Drive video -> [spec](file:///D:/DC-STUDIO/vendraflow/docx/specs/M8-seeder-evals-tests-submission/C8.3-ai-eval-suite-and-submission/MC8.3.2-architecture-diagram-ci-readme-demo.md)
