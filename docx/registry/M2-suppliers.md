# Registry: M2 - Supplier Management & Performance

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Database Models (`[PLANNED]`)
- `suppliers` (`backend/app/models/supplier.py`): `id`, `organization_id`, `name`, `code`, `contact_name`, `contact_email`, `contact_phone`, `categories` (JSONB/ARRAY), `supplied_products` (JSONB), `payment_terms`, `default_lead_time_days`, `delivery_performance_score`, `quality_rating`, `risk_level`, `is_active`, `created_at`, `updated_at`.

## 2. Backend Services & Repositories (`[PLANNED]`)
- `backend/app/repositories/supplier_repo.py`: Tenant-scoped search, category/rating/payment-term filtering, bulk lookup by IDs.
- `backend/app/services/supplier_service.py`: CRUD + supplier performance & historical quotations/POs aggregation.

## 3. Controllers & Routes (`[PLANNED]`)
- `backend/app/api/v1/suppliers.py`:
  - `GET /api/v1/suppliers` (search, category, min_rating, payment_terms, risk_level, page, page_size)
  - `POST /api/v1/suppliers` (`super_admin`, `org_admin`, `procurement_manager`)
  - `GET /api/v1/suppliers/{supplier_id}` (includes historical quotations & PO summary)
  - `PATCH /api/v1/suppliers/{supplier_id}` (`super_admin`, `org_admin`, `procurement_manager`)
  - `POST /api/v1/suppliers/compare` (side-by-side profile comparison)

## 4. Client API & Frontend UI (`[PLANNED]`)
- `frontend/src/lib/api/suppliers.ts`
- Pages: `/suppliers` (Directory + Search/Filter + Add/Edit modal), `/suppliers/[id]` (Profile + History + Comparison Drawer).

## 5. Cross-Module Dependencies
- Linked from `M4` (`supplier_quotations.supplier_id`), `M5` (`lookup_authorized_suppliers` tool & Supplier Comparison Agent), `M6` (`purchase_orders.supplier_id`), `M7` (active supplier KPIs).
