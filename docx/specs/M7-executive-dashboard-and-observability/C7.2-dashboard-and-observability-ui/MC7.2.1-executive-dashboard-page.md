# MC7.2.1 - Executive Dashboard UI Page

**Module:** M7-executive-dashboard-and-observability | **Chunk:** C7.2-dashboard-and-observability-ui

## 6-Layer Lifecycle Specification
1. **API:** `GET /api/v1/dashboard/summary` + `GET /api/v1/workflows?status=paused_hitl`.
2. **UI (`frontend/src/app/dashboard/page.tsx`):**
   - **Row 1 (Procurement KPIs - 4 cards):** Total Purchase Requests, Active Suppliers, Pending Approvals, Approved Purchase Orders.
   - **Row 2 (Financial & AI KPIs - 4 cards):** Total Procurement Expenses, Estimated Savings, AI Requests & Total Tokens, Estimated AI Cost & Avg Processing Time.
   - **Row 3 (Visual Analytics):** Spend vs Estimated Savings SVG/Recharts bar chart + PR Lifecycle Status breakdown bars.
   - **Row 4 (Actionable Queues):** "Pending HITL Approvals" table with direct `Review & Approve` links to `/workflows/[id]`, plus recent PRs.

## Verification Gate
- Switching org via Demo Role Switcher or Super Admin org dropdown updates every KPI card and chart accurately from Postgres.
