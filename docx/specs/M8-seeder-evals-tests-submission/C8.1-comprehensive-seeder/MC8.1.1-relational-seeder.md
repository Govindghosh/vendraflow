# MC8.1.1 - Idempotent Relational Seeder (3 Orgs, 20+ Users, 30+ Suppliers, 50+ PRs, 20+ POs)

**Module:** M8-seeder-evals-tests-submission | **Chunk:** C8.1-comprehensive-seeder

## 6-Layer Lifecycle Specification
1. **Seeder (`backend/app/seeds/seed_all.py` + `relational_seed.py`):**
   - Idempotent (`--reset` optional flag or upsert by natural keys `slug`/`email`/`pr_number`/`po_number`).
   - Fake data only (zero real company names/logos/text):
     - **3 Organizations:** `Apex Manufacturing Corp`, `Nova Industrial Systems`, `Vertex Robotics Ltd`.
     - **21 Users (7 per org + 1 global Super Admin):** Covering `super_admin`, `org_admin`, `procurement_manager`, `employee`, `approver` with shared documented demo password (`VendraDemo!2026`).
     - **33 Suppliers (11 per org):** Realistic industrial components, CNC tooling, packaging, electronics, PPE, logistics with varied ratings, payment terms, lead times, and risk levels.
     - **54 Purchase Requests (18 per org):** Distributed across `draft`, `submitted`, `under_review`, `ai_processing`, `awaiting_hitl`, `approved`, `rejected`, `po_issued`.
     - **21 Purchase Orders (7 per org):** Complete with `po_line_items` and frozen `immutable_snapshot` JSON.
     - Sample `workflow_runs`, `workflow_steps`, `hitl_reviews`, and `ai_execution_logs` across completed, paused HITL, and failed stages (so reviewers can immediately test "Resume Failed Stage" in UI!).

## Verification Gate
- Running `python -m app.seeds.seed_all` twice in a row produces identical exact counts (`>=3` orgs, `>=20` users, `>=30` suppliers, `>=50` PRs, `>=20` POs) without duplicate errors.
