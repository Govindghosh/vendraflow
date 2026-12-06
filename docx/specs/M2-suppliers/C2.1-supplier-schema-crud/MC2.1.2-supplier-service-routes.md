# MC2.1.2 - Supplier Repository, Service, Controller & Routes

**Module:** M2-suppliers | **Chunk:** C2.1-supplier-schema-crud

## 6-Layer Lifecycle Specification
1. **Repository (`backend/app/repositories/supplier_repo.py`):** Subclasses `TenantRepository`; implements `search_suppliers(org_id, q, category, min_rating, payment_terms, risk_level, is_active, page, page_size)`.
2. **Service (`backend/app/services/supplier_service.py`):**
   - CRUD operations + `get_supplier_with_history(org_id, supplier_id)` aggregating historical quotations count, PO count, total spend, and average lead time.
   - `compare_suppliers(org_id, supplier_ids)` returning normalized side-by-side matrix.
3. **Controller & Routes (`backend/app/api/v1/suppliers.py`):**
   - `GET /api/v1/suppliers` (all authenticated org roles)
   - `POST /api/v1/suppliers` (`super_admin`, `org_admin`, `procurement_manager`)
   - `GET /api/v1/suppliers/{supplier_id}` (all authenticated org roles)
   - `PATCH /api/v1/suppliers/{supplier_id}` (`super_admin`, `org_admin`, `procurement_manager`)
   - `POST /api/v1/suppliers/compare` (all authenticated org roles)
4. **Client API (`frontend/src/lib/api/suppliers.ts`):** Typed `listSuppliers`, `getSupplier`, `createSupplier`, `updateSupplier`, `compareSuppliers`.

## Verification Gate
- API tests verify search/filter pagination, `employee` gets `403` on `POST /suppliers`, and Org B cannot read Org A's supplier (`404`).
