# Registry: M2 - Supplier Management & Performance

**Last verified:** 2026-12-06 / M2 verified (`pytest` 11/11, `ruff` 0 errors, `next build` pass)

## 1. Database Models (`[VERIFIED]`)
- `Supplier` (`suppliers`) & `RiskLevel` in [supplier.py](../../backend/app/models/supplier.py): `id`, `organization_id`, `name`, `code`, `contact_name`, `contact_email`, `contact_phone`, `categories`, `supplied_products`, `payment_terms`, `default_lead_time_days`, `delivery_performance_score`, `quality_rating`, `risk_level`, `is_active`, `notes`, `created_at`, `updated_at`.
- Migration: [0003_m2_suppliers.py](../../backend/alembic/versions/0003_m2_suppliers.py).

## 2. Backend Services & Repositories (`[VERIFIED]`)
- [supplier_repo.py](../../backend/app/repositories/supplier_repo.py): `SupplierRepository` (`search_suppliers`, `get_by_code`, `get_many_by_ids`).
- [supplier_service.py](../../backend/app/services/supplier_service.py): `list_suppliers`, `create_supplier`, `get_supplier_detail`, `update_supplier`, `compare_suppliers_profiles`.

## 3. Controllers & Routes (`[VERIFIED]`)
- [suppliers.py](../../backend/app/api/v1/suppliers.py): `GET /suppliers`, `POST /suppliers`, `POST /suppliers/compare`, `GET /suppliers/{supplier_id}`, `PATCH /suppliers/{supplier_id}`.

## 4. Client API & Frontend UI (`[VERIFIED]`)
- [types/supplier.ts](../../frontend/src/types/supplier.ts), [lib/api/suppliers.ts](../../frontend/src/lib/api/suppliers.ts).
- Components: [SupplierFormModal.tsx](../../frontend/src/components/suppliers/SupplierFormModal.tsx), [SupplierComparisonDrawer.tsx](../../frontend/src/components/suppliers/SupplierComparisonDrawer.tsx).
- Pages: [suppliers/page.tsx](../../frontend/src/app/suppliers/page.tsx), [suppliers/[id]/page.tsx](../../frontend/src/app/suppliers/[id]/page.tsx).
