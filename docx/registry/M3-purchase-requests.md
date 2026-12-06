# Registry: M3 - Purchase Request Lifecycle

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Database Models (`[PLANNED]`)
- `purchase_requests` (`backend/app/models/purchase_request.py`): `id`, `organization_id`, `pr_number`, `requester_id`, `title`, `department`, `priority` (`low|medium|high|critical`), `estimated_budget`, `currency`, `expected_delivery_date`, `justification`, `supporting_notes`, `status` (`draft|submitted|under_review|ai_processing|awaiting_hitl|approved|rejected|po_issued`), `reviewer_id`, `rejection_reason`, `created_at`, `updated_at`.
- `pr_line_items` (`backend/app/models/purchase_request.py`): `id`, `organization_id`, `purchase_request_id`, `item_name`, `sku_or_spec`, `quantity`, `unit`, `target_unit_price`.
- `pr_status_history` (`backend/app/models/purchase_request.py`): `id`, `organization_id`, `purchase_request_id`, `from_status`, `to_status`, `changed_by`, `comment`, `created_at`.

## 2. Backend Services & Routes (`[PLANNED]`)
- `backend/app/services/pr_service.py`: Validated state transitions, role scoping (`employee` sees own PRs), audit log insertion.
- `backend/app/api/v1/purchase_requests.py`:
  - `GET /api/v1/purchase-requests`
  - `POST /api/v1/purchase-requests`
  - `GET /api/v1/purchase-requests/{pr_id}`
  - `PATCH /api/v1/purchase-requests/{pr_id}` (only in `draft`)
  - `POST /api/v1/purchase-requests/{pr_id}/submit`
  - `POST /api/v1/purchase-requests/{pr_id}/review`
  - `POST /api/v1/purchase-requests/{pr_id}/approve`
  - `POST /api/v1/purchase-requests/{pr_id}/reject`

## 4. Client API & Frontend UI (`[PLANNED]`)
- `frontend/src/lib/api/purchase-requests.ts`
- Pages: `/purchase-requests`, `/purchase-requests/new`, `/purchase-requests/[id]` (central PR workspace linking Quotations, AI Workflow, HITL, and PO).
