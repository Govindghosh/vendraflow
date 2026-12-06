# MC6.2.1 - Immutable Purchase Order Models, Snapshot & Finalization Service

**Module:** M6-hitl-and-purchase-orders | **Chunk:** C6.2-immutable-purchase-orders

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/purchase_order.py` + Alembic migration):**
   - `purchase_orders` (`TenantScopedMixin`): `po_number` (unique per org), `purchase_request_id` (FK, unique), `workflow_run_id` (FK), `supplier_id` (FK), `approved_quotation_id` (FK), `hitl_review_id` (FK), `approved_by` (FK -> `users.id`), `status` (`issued|acknowledged|fulfilled|cancelled`), `subtotal`, `tax_amount`, `shipping_cost`, `discount_amount`, `grand_total`, `currency`, `immutable_snapshot` (JSONB storing full frozen quotation lines, deterministic totals, approval comments/timestamps, and cited policy chunks), `issued_at`.
   - `po_line_items` (`TenantScopedMixin`): `purchase_order_id` (FK), `product_name`, `quantity`, `unit_price`, `tax_rate_percent`, `line_total`, `tax_amount`.
2. **Service (`backend/app/services/po_service.py`):**
   - `finalize_purchase_order(...)` verifies a valid `hitl_reviews` row with `decision in ('approved', 'corrected')` exists; raises `HITL_APPROVAL_REQUIRED` (`409`) otherwise.
   - Freezes `immutable_snapshot` so later edits to supplier profiles or policies NEVER mutate an issued PO.
3. **Controller & Routes (`backend/app/api/v1/purchase_orders.py`):**
   - `GET /api/v1/purchase-orders` (paginated, filter by status/supplier)
   - `GET /api/v1/purchase-orders/{po_id}`
   - `POST /api/v1/purchase-orders/finalize` (explicit confirmation endpoint guarded by `approver`, `org_admin`, `super_admin` + existing HITL approval)

## Verification Gate
- Test confirms `POST /purchase-orders/finalize` without prior HITL approval returns `409 HITL_APPROVAL_REQUIRED`, and modifying a supplier name later does NOT alter `po.immutable_snapshot`.
