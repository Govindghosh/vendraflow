# MC2.2.1 - Suppliers Directory Page & Create/Edit Modal

**Module:** M2-suppliers | **Chunk:** C2.2-supplier-ui-directory-detail

## 6-Layer Lifecycle Specification
1. **API & State:** Uses `frontend/src/lib/api/suppliers.ts`.
2. **UI (`frontend/src/app/suppliers/page.tsx` + `components/suppliers/SupplierFormModal.tsx`):**
   - Search bar (debounced query), filters (`Category`, `Min Rating`, `Payment Terms`, `Risk Level`).
   - Tabular directory showing: Supplier Name & Code, Categories badges, Products count, Payment Terms, Lead Time (days), Delivery Score (%), Rating (`/ 5.0`), Risk badge, and checkbox selection for side-by-side comparison.
   - "Add Supplier" button and row "Edit" action visible only to `procurement_manager`, `org_admin`, `super_admin`.
   - Clicking 2+ rows enables "Compare Selected" drawer trigger.

## Verification Gate
- Search & filters trigger real API requests; creating/editing a supplier updates the directory immediately.
