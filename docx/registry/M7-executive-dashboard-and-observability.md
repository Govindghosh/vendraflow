# Registry: M7 - Executive Dashboard & AI Observability

**Last verified:** 2026-12-06 / M7 verified (`pytest` 21/21, `ruff` 0 errors, `next build` pass)

## 1. Backend Services & Routes (`[VERIFIED]`)
- [dashboard_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/dashboard_service.py): `get_dashboard_summary` (all 10 tenant-scoped KPIs + PR status breakdown + pending HITL queue).
- [observability_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/observability_service.py): `list_observability_logs` (filtered trace telemetry + cost/token/fallback/injection aggregates without exposing raw document content).
- [dashboard_obs.py](file:///D:/DC-STUDIO/vendraflow/backend/app/schemas/dashboard_obs.py), [dashboard.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/dashboard.py) (`GET /dashboard/summary`), [observability.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/observability.py) (`GET /observability/logs`).

## 2. Client API & Frontend UI (`[VERIFIED]`)
- [types/dashboard-obs.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/types/dashboard-obs.ts), [lib/api/dashboard.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/api/dashboard.ts).
- Pages: [dashboard/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/dashboard/page.tsx), [observability/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/observability/page.tsx).
