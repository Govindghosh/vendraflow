# MC5.3.2 - LangGraph 3-Agent Parallel Workflow & HITL Interrupt Graph

**Module:** M5-deterministic-engine-and-agents | **Chunk:** C5.3-langgraph-orchestration-and-persistence

## 6-Layer Lifecycle Specification
1. **LangGraph Graph (`backend/app/ai/graph.py`):**
   - `ProcurementWorkflowState` (TypedDict / Pydantic state): `workflow_run_id`, `organization_id`, `user_id`, `user_role`, `purchase_request_id`, `quotation_ids`, `weights`, `extracted_quotes`, `supplier_profiles`, `policy_verification`, `deterministic_ranking`, `comparison_rationale`, `draft_po_payload`, `hitl_decision`, `completed_stages`, `simulate_fail_stage`.
   - **Nodes & Topology:**
     - **Stage 1 (`document_extraction`):** Runs Document Extraction Agent (`MC4.1.2`) across attached quotations (skips if already `completed` in `workflow_steps`).
     - **Parallel Fan-Out (Stage 2A & 2B concurrently):**
       - **Stage 2A (`policy_verification`):** Policy Verification Agent calls `search_procurement_policies` tool (Hybrid RAG) to check budget approval thresholds, payment terms, warranty, and delivery compliance—returning `compliant|warning|non_compliant` + mandatory citations.
       - **Stage 2B (`supplier_comparison`):** Calls `lookup_authorized_suppliers` tool + `pricing_engine` (`MC5.1.1`, `MC5.1.2`), then Comparison Agent generates evidence-grounded rationale citing deterministic table & policy citations.
     - **Stage 3 (`deterministic_scoring_and_draft`):** Consolidates deterministic ranking + invokes `prepare_draft_purchase_order` tool (guarded, returns `draft_po_payload`).
     - **Stage 4 (`hitl_approval`):** Calls LangGraph `interrupt(...)` pausing execution in `paused_hitl` state until `Approver` submits decision (`MC6.1.1`).
     - **Stage 5 (`finalize_po`):** Triggered only after HITL `approved` / `corrected`; invokes `po_service.create_immutable_po(...)`.
   - Every node records step start/finish/error/attempt_count in `workflow_steps` and respects `completed_stages` idempotency on resume.

## Verification Gate
- Graph runs in `AI_PROVIDER=mock`, executes Stages 2A & 2B in parallel, persists all stage outputs, and pauses cleanly at `paused_hitl`.
