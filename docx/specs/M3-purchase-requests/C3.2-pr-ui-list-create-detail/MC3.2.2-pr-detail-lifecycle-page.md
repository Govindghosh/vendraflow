# MC3.2.2 - Purchase Request Detail Workspace Hub

**Module:** M3-purchase-requests | **Chunk:** C3.2-pr-ui-list-create-detail

## 6-Layer Lifecycle Specification
1. **UI (`frontend/src/app/purchase-requests/[id]/page.tsx`):**
   - Lifecycle stepper (`Draft` -> `Submitted` -> `Under Review` -> `AI Processing` -> `Awaiting HITL` -> `Approved` -> `PO Issued`).
   - Line items table + budget card.
   - Action bar conditioned by PR status & user role (`Submit`, `Start Review`, `Approve`, `Reject` with comment modal).
   - **Connected Tabs / Sections** (populated by `M4`, `M5`, `M6`):
     - Uploaded Quotations panel (`M4` `MC4.1.3`) + "Run AI Procurement Workflow" trigger (`M5` `MC5.3.3`)
     - Linked Workflow Runs list (`M5`/`M6`)
     - Linked Purchase Order card (`M6`)
     - Status Audit History timeline.

## Verification Gate
- Full PR lifecycle transitions work end-to-end from `/purchase-requests/[id]` and persist across refresh.
