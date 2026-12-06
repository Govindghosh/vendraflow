# MC3.1.1 - Purchase Request, Line Items & Status History Models

**Module:** M3-purchase-requests | **Chunk:** C3.1-pr-schema-state-machine

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/purchase_request.py` + Alembic migration):**
   - `PRStatus` enum: `draft`, `submitted`, `under_review`, `ai_processing`, `awaiting_hitl`, `approved`, `rejected`, `po_issued`.
   - `PRPriority` enum: `low`, `medium`, `high`, `critical`.
   - `purchase_requests` (`TenantScopedMixin`): `pr_number` (unique per org), `requester_id` (FK -> `users.id`), `title`, `department`, `priority`, `estimated_budget` (Numeric(14,2)), `currency`, `expected_delivery_date` (date), `justification` (text), `supporting_notes` (text), `status` (`PRStatus`), `reviewer_id` (nullable FK), `rejection_reason` (nullable text).
   - `pr_line_items` (`TenantScopedMixin`): `purchase_request_id` (FK), `item_name`, `sku_or_spec`, `quantity` (Numeric(12,3)), `unit`, `target_unit_price` (Numeric(14,2)).
   - `pr_status_history` (`TenantScopedMixin`): `purchase_request_id` (FK), `from_status`, `to_status`, `changed_by` (FK), `comment`, `created_at`.

## Verification Gate
- Migration creates all 3 tables cleanly with tenant indexes.
