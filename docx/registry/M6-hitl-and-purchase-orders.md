# Registry: M6 - HITL Review & Immutable Purchase Orders

**Last verified:** 2026-12-06 / M6 verified (`pytest` 20/20, `ruff` 0 errors, `next build` pass)

## 1. Database Models (`[VERIFIED]`)
- `HITLReview` (`hitl_reviews`), `HITLDecision`, `PurchaseOrder` (`purchase_orders`), `POLineItem` (`po_line_items`), `POStatus` in [purchase_order.py](file:///D:/DC-STUDIO/vendraflow/backend/app/models/purchase_order.py).
- Migration: [0007_m6_hitl_po.py](file:///D:/DC-STUDIO/vendraflow/backend/alembic/versions/0007_m6_hitl_po.py).

## 2. Backend Services & Routes (`[VERIFIED]`)
- [hitl_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/hitl_service.py): `submit_hitl_decision` (corrections + live deterministic recalculation, approval, rejection, separation of duties).
- [po_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/po_service.py): `PurchaseOrderRepository`, `finalize_purchase_order` (HITL gate + immutable JSON snapshot).
- [workflows.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/workflows.py): `POST /workflows/{workflow_id}/hitl-decision`.
- [purchase_orders.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/purchase_orders.py): `GET /purchase-orders`, `GET /purchase-orders/{po_id}`, `POST /purchase-orders/finalize`.

## 3. Client API & Frontend UI (`[VERIFIED]`)
- [types/hitl-po.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/types/hitl-po.ts), [lib/api/purchase-orders.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/api/purchase-orders.ts), [lib/api/workflows.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/api/workflows.ts).
- Pages: [workflows/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/workflows/page.tsx), [workflows/[id]/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/workflows/[id]/page.tsx), [purchase-orders/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/purchase-orders/page.tsx), [purchase-orders/[id]/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/purchase-orders/[id]/page.tsx).
