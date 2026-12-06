# MC6.1.2 - AI Workflow Inspector, Weight Sliders & HITL Review UI

**Module:** M6-hitl-and-purchase-orders | **Chunk:** C6.1-hitl-approval-corrections

## 6-Layer Lifecycle Specification
1. **Client API:** `frontend/src/lib/api/workflows.ts`.
2. **UI Pages & Components:**
   - `/workflows` (`frontend/src/app/workflows/page.tsx`): List of all org workflow runs with PR link, status badge, current stage, duration, and quick filter (`All`, `Paused HITL`, `Failed`, `Completed`).
   - `/workflows/[id]` (`frontend/src/app/workflows/[id]/page.tsx`):
     - **Stage Pipeline Stepper:** Shows Stages 1, 2A & 2B (parallel badge), 3, 4 (`HITL`), 5 (`Finalize PO`) with timestamps, attempt counts, expandable input/output JSON, error banner, and `Resume Failed Stage` button when `status === 'failed'`.
     - **Comparison & Weight Sliders Panel:** 5 sliders (`Cost`, `Delivery`, `Availability`, `Payment Terms`, `Performance` normalized to 100%) calling `/recalculate` and updating the comparison table deterministically, alongside AI rationale & Policy RAG citation cards.
     - **Security Alert:** Prominent banner if any quotation triggered `injection_detected=true`.
     - **HITL Review & Correction Panel:** Allows selecting winning quotation, editing extracted line-item prices/taxes/lead days inline, entering reviewer comments, and clicking `Approve & Issue PO` or `Reject` (role-gated for `Approver`/`Org Admin`).

## Verification Gate
- Full UI walkthrough: inspect stages, move weight slider to watch ranking update, resume a failed run, edit an extracted price, and approve to navigate directly to the generated `/purchase-orders/[id]`.
