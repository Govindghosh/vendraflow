# MC3.1.2 - Purchase Request CRUD & Validated State Machine Service/Routes

**Module:** M3-purchase-requests | **Chunk:** C3.1-pr-schema-state-machine

## 6-Layer Lifecycle Specification
1. **Repository & Service (`backend/app/services/pr_service.py`):**
   - Enforces valid state transition map (`draft -> submitted`, `submitted -> under_review|rejected`, `under_review -> ai_processing|approved|rejected`, `ai_processing -> awaiting_hitl`, `awaiting_hitl -> approved|rejected`, `approved -> po_issued`). Invalid transitions raise `STATE_TRANSITION_INVALID` (`409`).
   - `employee` role can read/edit only their own `requester_id == current_user.id` PRs; edits allowed only in `draft`.
   - Every transition appends a `pr_status_history` audit record.
2. **Controller & Routes (`backend/app/api/v1/purchase_requests.py`):**
   - `GET /api/v1/purchase-requests` (filter by status, department, priority, search, page)
   - `POST /api/v1/purchase-requests` (`employee`, `procurement_manager`, `org_admin`, `super_admin`)
   - `GET /api/v1/purchase-requests/{pr_id}`
   - `PATCH /api/v1/purchase-requests/{pr_id}` (draft only)
   - `POST /api/v1/purchase-requests/{pr_id}/submit`
   - `POST /api/v1/purchase-requests/{pr_id}/review` (`procurement_manager`, `approver`, `org_admin`, `super_admin`)
   - `POST /api/v1/purchase-requests/{pr_id}/approve` (`approver`, `org_admin`, `super_admin`)
   - `POST /api/v1/purchase-requests/{pr_id}/reject` (`procurement_manager`, `approver`, `org_admin`, `super_admin`)
3. **Client API (`frontend/src/lib/api/purchase-requests.ts`):** Typed functions for all endpoints above.

## Verification Gate
- Tests verify state transitions, employee isolation to own PRs, and `403` when employee tries `/approve`.
