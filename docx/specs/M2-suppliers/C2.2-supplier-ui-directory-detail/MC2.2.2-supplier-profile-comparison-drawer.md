# MC2.2.2 - Supplier Profile Detail Page & Side-by-Side Comparison Drawer

**Module:** M2-suppliers | **Chunk:** C2.2-supplier-ui-directory-detail

## 6-Layer Lifecycle Specification
1. **API:** `GET /api/v1/suppliers/{id}` and `POST /api/v1/suppliers/compare`.
2. **UI:**
   - `/suppliers/[id]` (`frontend/src/app/suppliers/[id]/page.tsx`): Contact card, supplied products table, delivery performance & quality rating KPIs, historical quotations list, and past POs table.
   - `SupplierComparisonDrawer` (`frontend/src/components/suppliers/SupplierComparisonDrawer.tsx`): Side-by-side matrix comparing delivery score, rating, payment terms, default lead time, and risk level.

## Verification Gate
- Navigating to `/suppliers/[id]` renders real history; selecting 2+ suppliers opens comparison drawer populated from `/suppliers/compare`.
