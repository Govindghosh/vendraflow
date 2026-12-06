# VendraFlow - Master Codebase Traceability Registry

**Last verified:** 2026-12-07 / M0-M8 Complete (Host SQLite + Mock AI verified; Live Docker pgvector pending)  
**Legend:** `[VERIFIED]` read directly from code | `[PLANNED]` designed in `docx/specs/` awaiting implementation | `[INFERRED]` deduced, must verify | `[UNKNOWN]` unexamined

This master index links to per-module traceability registries in `docx/registry/` and full mini-chunk lifecycle specs in `docx/specs/`.

| Module ID | Module Name | Registry File | Spec Folder | Status |
|---|---|---|---|---|
| `M0` | Foundation, Infra, DB Core & AI Gateway | [M0-foundation-infra.md](registry/M0-foundation-infra.md) | `docx/specs/M0-foundation-infra/` | `[VERIFIED]` |
| `M1` | Multi-Tenant Auth & 5-Role RBAC | [M1-auth-tenancy-rbac.md](registry/M1-auth-tenancy-rbac.md) | `docx/specs/M1-auth-tenancy-rbac/` | `[VERIFIED]` |
| `M2` | Supplier Management & Performance | [M2-suppliers.md](registry/M2-suppliers.md) | `docx/specs/M2-suppliers/` | `[VERIFIED]` |
| `M3` | Purchase Request Lifecycle | [M3-purchase-requests.md](registry/M3-purchase-requests.md) | `docx/specs/M3-purchase-requests/` | `[VERIFIED]` |
| `M4` | AI Document Processing & Knowledge Base RAG | [M4-documents-and-rag.md](registry/M4-documents-and-rag.md) | `docx/specs/M4-documents-and-rag/` | `[VERIFIED]` |
| `M5` | Deterministic Engine, Tools & LangGraph Agents | [M5-deterministic-engine-and-agents.md](registry/M5-deterministic-engine-and-agents.md) | `docx/specs/M5-deterministic-engine-and-agents/` | `[VERIFIED]` |
| `M6` | HITL Review & Immutable Purchase Orders | [M6-hitl-and-purchase-orders.md](registry/M6-hitl-and-purchase-orders.md) | `docx/specs/M6-hitl-and-purchase-orders/` | `[VERIFIED]` |
| `M7` | Executive Dashboard & AI Observability | [M7-executive-dashboard-and-observability.md](registry/M7-executive-dashboard-and-observability.md) | `docx/specs/M7-executive-dashboard-and-observability/` | `[VERIFIED]` |
| `M8` | Seeder, Automated Tests, 15+ Evals & Submission | [M8-seeder-evals-tests-submission.md](registry/M8-seeder-evals-tests-submission.md) | `docx/specs/M8-seeder-evals-tests-submission/` | `[VERIFIED]` |
