# MC6.1.1 - HITL Decision, Extraction Corrections & Graph Resumption Service/Routes

**Module:** M6-hitl-and-purchase-orders | **Chunk:** C6.1-hitl-approval-corrections

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/hitl.py` + Alembic migration):**
   - `hitl_reviews` (`TenantScopedMixin`): `workflow_run_id` (FK), `reviewer_id` (FK -> `users.id`), `decision` (`approved|rejected|corrected`), `selected_quotation_id` (nullable FK), `corrections_json` (JSONB: field overrides e.g. `unit_price`, `tax_rate_percent`, `delivery_lead_days`), `comments` (text), `created_at`.
2. **Service (`backend/app/services/hitl_service.py`):**
   - Validates workflow is `paused_hitl` and user has `approver`, `org_admin`, or `super_admin` role (final approval/rejection blocked for `employee` and `procurement_manager` if separation-of-duties enforced).
   - If `corrections_json` supplied: updates `supplier_quotations.extracted_payload` & `quotation_line_items`, marks quotation `extraction_status='corrected'`, and immediately re-runs `pricing_engine` (`MC5.1.1` & `MC5.1.2`) + refreshes `draft_po_payload`.
   - If `decision == 'approved'` (or `corrected` + `approve_after_correction=True`): records `hitl_reviews`, resumes LangGraph `Command(resume=...)` to execute Stage 5 (`finalize_po`), creating immutable PO and updating PR to `po_issued`.
   - If `decision == 'rejected'`: updates workflow `rejected` and PR `rejected` with reviewer comments.
3. **Controller & Routes (`backend/app/api/v1/workflows.py`):**
   - `POST /api/v1/workflows/{workflow_id}/hitl-decision` (`approver`, `org_admin`, `super_admin`; `procurement_manager` allowed only to submit `corrections_json` without finalizing approval).
4. **Client API (`frontend/src/lib/api/workflows.ts`):** `submitHitlDecision`.

## Verification Gate
- Test verifies `employee` and `procurement_manager` get `403` on final `approved` decision; `approver` correcting a unit price recalculates `grand_total` deterministically before generating PO.
