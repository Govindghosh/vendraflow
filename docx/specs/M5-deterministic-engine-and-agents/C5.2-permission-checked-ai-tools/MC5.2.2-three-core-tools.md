# MC5.2.2 - Three Permission-Checked Core Procurement Tools

**Module:** M5-deterministic-engine-and-agents | **Chunk:** C5.2-permission-checked-ai-tools

## 6-Layer Lifecycle Specification
1. **Tools (`backend/app/ai/tools.py`):**
   - **Tool 1: `lookup_authorized_suppliers`**
     - Input: `LookupSuppliersInput(category: Optional[str], supplier_ids: Optional[list[UUID]])`
     - Allowed roles: `super_admin`, `org_admin`, `procurement_manager`, `approver`, `employee`
     - Queries `SupplierRepository` strictly scoped to `ctx.organization_id` + `is_active=True`. Returns verified supplier ratings, payment terms, and risk levels (preventing fabricated supplier info).
   - **Tool 2: `search_procurement_policies`**
     - Input: `SearchPoliciesInput(query: str, top_k: int = 5)`
     - Allowed roles: all 5 org roles
     - Calls `rag_service.hybrid_search(ctx.organization_id, query, top_k)` returning verified policy chunks with document title, section, and chunk IDs for mandatory citations.
   - **Tool 3: `prepare_draft_purchase_order`**
     - Input: `PrepareDraftPOInput(purchase_request_id: UUID, selected_quotation_id: UUID, policy_citations: list[str])`
     - Allowed roles: `super_admin`, `org_admin`, `procurement_manager`, `approver` (`employee` blocked!)
     - Requires human confirmation before final PO commit: constructs and validates a structured `draft_po_payload` (computed via `pricing_engine`) and returns `status="awaiting_human_confirmation"` without writing to `purchase_orders`.

## Verification Gate
- Tests verify all 3 tools enforce `organization_id`, `employee` cannot invoke `prepare_draft_purchase_order`, and `prepare_draft_purchase_order` never writes a `purchase_orders` row directly.
