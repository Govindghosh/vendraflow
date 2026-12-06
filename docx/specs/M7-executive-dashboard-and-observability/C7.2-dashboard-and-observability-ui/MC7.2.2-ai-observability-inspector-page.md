# MC7.2.2 - AI Observability & Security Audit Inspector UI

**Module:** M7-executive-dashboard-and-observability | **Chunk:** C7.2-dashboard-and-observability-ui

## 6-Layer Lifecycle Specification
1. **API:** `GET /api/v1/observability/logs`.
2. **UI (`frontend/src/app/observability/page.tsx`):**
   - Summary strip: Total Requests, Success Rate, Fallback Count, Prompt Injections Blocked, Total Cost (USD), Avg Latency (ms).
   - Filters: Agent (`document_extraction`, `supplier_comparison`, `policy_verification`), Status (`success`, `failed`, `timeout`, `rate_limited`), `Injection Flagged Only` toggle.
   - Trace Table: Timestamp, Trace ID, Agent, Model (with `Fallback` badge if `fallback_used`), Prompt Version, Input/Output Tokens, Cost (USD), Latency (ms), Tool Calls Metadata pill, Security Flag badge.
   - Drawer showing safe metadata JSON proving raw document content is redacted/omitted.

## Verification Gate
- Running a workflow + poisoned quotation immediately populates trace rows in `/observability` with accurate tokens, latency, cost, and `Injection Blocked` badge.
