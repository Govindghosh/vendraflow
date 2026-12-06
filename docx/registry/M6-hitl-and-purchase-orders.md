# Registry: M6 - HITL Review & Immutable Purchase Orders

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Database Models (`[PLANNED]`)
- `hitl_reviews` (`backend/app/models/hitl.py`): `id`, `organization_id`, `workflow_run_id`, `reviewer_id`, `decision` (`approved|rejected|corrected`), `selected_quotation_id`, `corrections_json` (JSONB), `comments`, `created_at`.
- `purchase_orders` (`backend/app/models/purchase_order.py`): `id`, `organization_id`, `po_number`, `purchase_request_id`, `workflow_run_id`, `supplier_id`, `approved_quotation_id`, `approved_by`, `status` (`issued|acknowledged|fulfilled|cancelled`), `subtotal`, `tax_amount`, `shipping_cost`, `discount_amount`, `grand_total`, `currency`, `immutable_snapshot` (JSONB: approved quotation, deterministic breakdown, approval history, cited policies), `issued_at`.
- `po_line_items` (`backend/app/models/purchase_order.py`): `id`, `organization_id`, `purchase_order_id`, `product_name`, `quantity`, `unit_price`, `tax_rate_percent`, `line_total`.

## 2. Backend Services & Routes (`[PLANNED]`)
- `backend/app/services/hitl_service.py`: Validates `Approver`/`Org Admin`/`Super Admin` role, applies extracted field corrections, re-runs deterministic pricing/scoring, logs `hitl_reviews`, resumes LangGraph `interrupt()`.
- `backend/app/services/po_service.py`: Creates immutable PO only when verified HITL approval exists, freezes JSON snapshot, transitions PR to `po_issued`.
- Routes:
  - `POST /api/v1/workflows/{id}/hitl-decision`
  - `GET /api/v1/purchase-orders`, `GET /api/v1/purchase-orders/{id}`, `POST /api/v1/purchase-orders/finalize`

## 3. Client API & Frontend UI (`[PLANNED]`)
- `frontend/src/lib/api/workflows.ts`, `frontend/src/lib/api/purchase-orders.ts`
- Pages: `/workflows/[id]` (HITL decision drawer, inline extracted value editor, weight sliders, policy citation panel), `/purchase-orders`, `/purchase-orders/[id]` (immutable PO snapshot + print view).
