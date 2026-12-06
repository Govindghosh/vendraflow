# Registry: M0 - Foundation, Infra, DB Core & AI Gateway

**Last verified:** 2026-12-06 / M0 verified (`pytest` 7/7, `ruff` 0 errors, `next build` pass)

## 1. Database Models (`[VERIFIED]`)
- `AIExecutionLog` (`ai_execution_logs`) in [ai_log.py](file:///D:/DC-STUDIO/vendraflow/backend/app/models/ai_log.py): `id`, `organization_id`, `workflow_run_id`, `trace_id`, `agent_name`, `provider`, `model_name`, `fallback_used`, `prompt_version`, `input_tokens`, `output_tokens`, `estimated_cost_usd`, `latency_ms`, `status`, `error_code`, `tool_calls_json`, `injection_flagged`, `created_at`, `updated_at`.
- Migration: [0001_m0_foundation.py](file:///D:/DC-STUDIO/vendraflow/backend/alembic/versions/0001_m0_foundation.py) (`CREATE EXTENSION IF NOT EXISTS vector`, `ai_execution_logs` + indexes).

## 2. Backend Core & Services (`[VERIFIED]`)
- [config.py](file:///D:/DC-STUDIO/vendraflow/backend/app/core/config.py): `Settings` & `get_settings()`.
- [logging.py](file:///D:/DC-STUDIO/vendraflow/backend/app/core/logging.py): `RedactingJsonFormatter`, `request_id_ctx`, `redact_value`.
- [exceptions.py](file:///D:/DC-STUDIO/vendraflow/backend/app/core/exceptions.py): `AppError`, `UnauthorizedError`, `ForbiddenError`, `TenantIsolationError`, `NotFoundError`, `StateTransitionError`, `HITLApprovalRequiredError`, unified JSON error handlers.
- [base.py](file:///D:/DC-STUDIO/vendraflow/backend/app/db/base.py) & [session.py](file:///D:/DC-STUDIO/vendraflow/backend/app/db/session.py): `Base`, `UUIDMixin`, `TimestampMixin`, `TenantScopedMixin`, `get_db`.
- [repositories/base.py](file:///D:/DC-STUDIO/vendraflow/backend/app/repositories/base.py): `TenantRepository` enforcing mandatory `organization_id` filtering.
- [gateway.py](file:///D:/DC-STUDIO/vendraflow/backend/app/ai/gateway.py) & [pricing.py](file:///D:/DC-STUDIO/vendraflow/backend/app/ai/pricing.py): `LLMGateway` (`gemini` + `mock`), timeout/retry/429 backoff/model fallback, deterministic 768-dim mock embeddings, `estimate_cost_usd`.
- [ai_log_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/ai_log_service.py): `record_ai_execution`.

## 3. Controllers & Routes (`[VERIFIED]`)
- `GET /api/v1/health` in [health.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/health.py) via [router.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/router.py) & [main.py](file:///D:/DC-STUDIO/vendraflow/backend/app/main.py).

## 4. Client API & Frontend Shell (`[VERIFIED]`)
- [api-client.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/api-client.ts) & [api.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/types/api.ts): `apiFetch`, `ApiClientError`, token & Super Admin `X-Organization-Id` headers.
- [AppShell.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/components/layout/AppShell.tsx) & [ui/index.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/components/ui/index.tsx): Sidebar, Topbar, `StatusBadge`, `Card`, `EmptyState`, `ErrorBanner`, `TableSkeleton`.
