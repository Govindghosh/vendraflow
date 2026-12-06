# MC2.1.1 - Supplier Models & Catalog Schema

**Module:** M2-suppliers | **Chunk:** C2.1-supplier-schema-crud

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/supplier.py` + Alembic migration):**
   - `suppliers` (inherits `UUIDMixin`, `TimestampMixin`, `TenantScopedMixin`):
     - `name` (str), `code` (str, unique per org via composite constraint `(organization_id, code)`), `contact_name`, `contact_email`, `contact_phone`, `categories` (JSONB list[str]), `supplied_products` (JSONB list[{name, sku, unit_price_hint}]), `payment_terms` (str, e.g. `"Net 30"`), `default_lead_time_days` (int), `delivery_performance_score` (Numeric(5,2), 0-100), `quality_rating` (Numeric(3,2), 0.00-5.00), `risk_level` (`low|medium|high`), `is_active` (bool).
2. **DTOs (`backend/app/schemas/supplier.py`):** `SupplierCreate`, `SupplierUpdate`, `SupplierDTO`, `SupplierDetailDTO`.

## Verification Gate
- Migration succeeds; unique constraint `(organization_id, code)` allows same supplier code across different orgs while blocking duplicates inside the same org.
