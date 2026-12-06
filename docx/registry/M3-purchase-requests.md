# Registry: M3 - Purchase Request Lifecycle

**Last verified:** 2026-12-06 / M3 verified (`pytest` 12/12, `ruff` 0 errors, `next build` pass)

## 1. Database Models (`[VERIFIED]`)
- `PurchaseRequest` (`purchase_requests`), `PRLineItem` (`pr_line_items`), `PRStatusHistory` (`pr_status_history`), `PRStatus`, `PRPriority` in [purchase_request.py](../../backend/app/models/purchase_request.py).
- Migration: [0004_m3_purchase_requests.py](../../backend/alembic/versions/0004_m3_purchase_requests.py).

## 2. Backend Services & Repositories (`[VERIFIED]`)
- [pr_repo.py](../../backend/app/repositories/pr_repo.py): `PurchaseRequestRepository` (`search_prs`, `get_detail_by_id`, `count_org_prs`).
- [pr_service.py](../../backend/app/services/pr_service.py): `list_purchase_requests`, `get_purchase_request_detail`, `create_purchase_request`, `update_draft_purchase_request`, `transition_purchase_request` (`ALLOWED_TRANSITIONS` state machine + employee scoping).

## 3. Controllers & Routes (`[VERIFIED]`)
- [purchase_requests.py](../../backend/app/api/v1/purchase_requests.py): `GET /purchase-requests`, `POST /purchase-requests`, `GET /purchase-requests/{pr_id}`, `PATCH /purchase-requests/{pr_id}`, `POST /purchase-requests/{pr_id}/{submit,review,approve,reject}`.

## 4. Client API & Frontend UI (`[VERIFIED]`)
- [types/purchase-request.ts](../../frontend/src/types/purchase-request.ts), [lib/api/purchase-requests.ts](../../frontend/src/lib/api/purchase-requests.ts).
- Pages: [purchase-requests/page.tsx](../../frontend/src/app/purchase-requests/page.tsx), [purchase-requests/new/page.tsx](../../frontend/src/app/purchase-requests/new/page.tsx), [purchase-requests/[id]/page.tsx](../../frontend/src/app/purchase-requests/[id]/page.tsx).
