# Registry: M0 - Foundation, Infra, DB Core & AI Gateway

**Last verified:** 2026-12-07 / Centralized `constants.py`, `constants.ts`, `env.ts`, and env tunables verified

## 1. Database Models (`[VERIFIED]`)
- `AIExecutionLog` (`ai_execution_logs`) in [ai_log.py](../../backend/app/models/ai_log.py): `id`, `organization_id`, `workflow_run_id`, `trace_id`, `agent_name`, `provider`, `model_name`, `fallback_used`, `prompt_version`, `input_tokens`, `output_tokens`, `estimated_cost_usd`, `latency_ms`, `status`, `error_code`, `tool_calls_json`, `injection_flagged`, `created_at`, `updated_at`.
- Migration: [0001_m0_foundation.py](../../backend/alembic/versions/0001_m0_foundation.py) (`CREATE EXTENSION IF NOT EXISTS vector`, `ai_execution_logs` + indexes).

## 2. Backend Core & Services (`[VERIFIED]`)
- [config.py](../../backend/app/core/config.py) & [constants.py](../../backend/app/core/constants.py): `Settings` (`.env` tunables + Postgres scheme normalization) & single centralized constants module (`MODEL_PRICING_PER_1M_USD`, scoring tables, pagination defaults, protocol headers, redaction keys).
- [logging.py](../../backend/app/core/logging.py): `RedactingJsonFormatter`, `request_id_ctx`, `redact_value`.
- [exceptions.py](../../backend/app/core/exceptions.py): `AppError`, `UnauthorizedError`, `ForbiddenError`, `TenantIsolationError`, `NotFoundError`, `StateTransitionError`, `HITLApprovalRequiredError`, unified JSON error handlers.
- [base.py](../../backend/app/db/base.py) & [session.py](../../backend/app/db/session.py): `Base`, `UUIDMixin`, `TimestampMixin`, `TenantScopedMixin`, `get_db`.
- [repositories/base.py](../../backend/app/repositories/base.py): `TenantRepository` enforcing mandatory `organization_id` filtering.
- [gateway.py](../../backend/app/ai/gateway.py) & [pricing.py](../../backend/app/ai/pricing.py): `LLMGateway` (`gemini` + `mock`), timeout/retry/429 backoff/model fallback, deterministic 768-dim mock embeddings, `estimate_cost_usd`.
- [ai_log_service.py](../../backend/app/services/ai_log_service.py): `record_ai_execution`.

## 3. Controllers & Routes (`[VERIFIED]`)
- `GET /api/v1/health` in [health.py](../../backend/app/api/v1/health.py) via [router.py](../../backend/app/api/v1/router.py) & [main.py](../../backend/app/main.py).

## 4. Client API & Frontend Shell (`[VERIFIED]`)
- [api-client.ts](../../frontend/src/lib/api-client.ts), [env.ts](../../frontend/src/lib/env.ts), [constants.ts](../../frontend/src/lib/constants.ts) & [api.ts](../../frontend/src/types/api.ts): Typed env loader, single centralized frontend constants module, `apiFetch` single-flight refresh, `ApiClientError`, token & `X-Organization-Id` headers.
- [AppShell.tsx](../../frontend/src/components/layout/AppShell.tsx) & [ui/index.tsx](../../frontend/src/components/ui/index.tsx): Sidebar, Topbar, `StatusBadge`, `Card`, `EmptyState`, `ErrorBanner`, `TableSkeleton`.
