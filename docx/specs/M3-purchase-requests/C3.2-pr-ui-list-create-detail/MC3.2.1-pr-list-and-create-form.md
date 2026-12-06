# MC3.2.1 - Purchase Requests List & Multi-Item Create/Draft Form

**Module:** M3-purchase-requests | **Chunk:** C3.2-pr-ui-list-create-detail

## 6-Layer Lifecycle Specification
1. **Client API:** `frontend/src/lib/api/purchase-requests.ts`.
2. **UI Pages:**
   - `/purchase-requests` (`frontend/src/app/purchase-requests/page.tsx`): Status tabs (`All`, `Draft`, `Submitted`, `Under Review`, `Awaiting HITL`, `Approved`, `PO Issued`, `Rejected`), priority filter, search bar, tabular PR list with tabular budget numbers, and "New Purchase Request" CTA.
   - `/purchase-requests/new` (`frontend/src/app/purchase-requests/new/page.tsx`): Dynamic line-item builder (add/remove items, quantity, unit, target price), department selector, priority, expected delivery date, estimated budget, justification, supporting notes, and two actions: "Save as Draft" and "Create & Submit".

## Verification Gate
- Creating a draft PR and submitting it transitions status cleanly and navigates to `/purchase-requests/[id]`.
