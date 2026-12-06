# MC6.2.2 - Purchase Orders Directory & Immutable Printable Detail UI

**Module:** M6-hitl-and-purchase-orders | **Chunk:** C6.2-immutable-purchase-orders

## 6-Layer Lifecycle Specification
1. **Client API (`frontend/src/lib/api/purchase-orders.ts`):** `listPurchaseOrders`, `getPurchaseOrder`.
2. **UI Pages:**
   - `/purchase-orders` (`frontend/src/app/purchase-orders/page.tsx`): Searchable PO table showing `PO Number`, `PR Ref`, `Supplier`, `Grand Total` (tabular), `Status`, `Approved By`, `Issued At`.
   - `/purchase-orders/[id]` (`frontend/src/app/purchase-orders/[id]/page.tsx`):
     - Header with `Immutable Snapshot` verification badge + `Print / Export` button (`window.print()` with clean `@media print` CSS).
     - Frozen Vendor & PR metadata, itemized line table with deterministic subtotal/tax/shipping/discount/grand total.
     - Approval History block (Approver name, timestamp, HITL comments, any human price corrections).
     - Applicable Policy References block listing cited policy documents & chunks preserved at issuance time.

## Verification Gate
- `/purchase-orders/[id]` renders all frozen snapshot sections accurately and hides sidebar navigation cleanly in print preview.
