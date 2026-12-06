# MC7.1.1 - Executive Dashboard & AI Observability Aggregation API

**Module:** M7-executive-dashboard-and-observability | **Chunk:** C7.1-dashboard-and-ai-metrics-api

## 6-Layer Lifecycle Specification
1. **DB:** Queries aggregated across `purchase_requests`, `suppliers`, `workflow_runs`, `purchase_orders`, and `ai_execution_logs`.
2. **Services (`backend/app/services/dashboard_service.py`, `observability_service.py`):**
   - `get_dashboard_summary(org_id, current_user)`:
     - Enforces tenant isolation (`employee` sees own PR scope or limited metrics; `super_admin` sees scoped org or global aggregate).
     - Computes exact metrics:
       - `total_purchase_requests`
       - `active_suppliers`
       - `pending_approvals` (PRs/workflows awaiting HITL or review)
       - `approved_purchase_orders`
       - `total_procurement_expenses` (`SUM(po.grand_total)` via Decimal)
       - `estimated_savings` (`SUM(MAX(0, pr.estimated_budget - po.grand_total))` via Decimal)
       - `total_ai_requests`, `total_tokens` (`input + output`), `estimated_ai_cost_usd`, `avg_processing_time_ms`, `failed_ai_requests`
       - `pr_status_breakdown` & `monthly_spend_vs_savings` series.
   - `list_ai_logs(org_id, filters, page, page_size)`: Filters by `agent_name`, `model_name`, `status`, `injection_flagged`; returns redacted trace summaries only.
3. **Controller & Routes (`backend/app/api/v1/dashboard.py`, `observability.py`):**
   - `GET /api/v1/dashboard/summary`
   - `GET /api/v1/observability/logs` (`super_admin`, `org_admin`, `procurement_manager`, `approver`)
4. **Client API (`frontend/src/lib/api/dashboard.ts`, `observability.ts`).**

## Verification Gate
- API tests confirm Org A dashboard totals never include Org B records, and `observability/logs` contains zero sensitive quotation text.
