# Registry: M7 - Executive Dashboard & AI Observability

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Backend Services & Routes (`[PLANNED]`)
- `backend/app/services/dashboard_service.py`: Aggregates tenant-isolated (or Super Admin scoped) KPIs:
  - `total_purchase_requests`, `active_suppliers`, `pending_approvals`, `approved_purchase_orders`
  - `total_procurement_expenses`, `estimated_savings`
  - `total_ai_requests`, `total_tokens`, `estimated_ai_cost_usd`, `avg_processing_latency_ms`, `failed_ai_requests`
  - Status breakdown & spend/savings series.
- `backend/app/services/observability_service.py`: Queries `ai_execution_logs` with filters (agent, model, status, injection_flagged) ensuring zero sensitive document content exposure.
- Routes: `GET /api/v1/dashboard/summary`, `GET /api/v1/observability/logs`.

## 2. Client API & Frontend UI (`[PLANNED]`)
- `frontend/src/lib/api/dashboard.ts`, `frontend/src/lib/api/observability.ts`
- Pages: `/dashboard` (KPI bento grid, charts, pending HITL queue), `/observability` (AI trace table, token/cost/latency breakdown, fallback & injection flags).
