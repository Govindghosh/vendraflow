# MC5.1.2 - Configurable Weighted Supplier Scoring Engine

**Module:** M5-deterministic-engine-and-agents | **Chunk:** C5.1-deterministic-pricing-scoring-engine

## 6-Layer Lifecycle Specification
1. **Service (`backend/app/services/pricing_engine.py`):**
   - `ScoringWeights(cost=35, delivery=20, availability=15, payment_terms=15, performance=15)` validated to sum to `100` (or auto-normalized deterministically).
   - Computes normalized 0-100 sub-scores across competing quotations for a PR:
     - `cost_score`: relative to lowest `grand_total` among quotes (capped 0-100).
     - `delivery_score`: relative to fastest `delivery_lead_days` and PR `expected_delivery_date`.
     - `availability_score`: percentage of line items `in_stock` vs `backordered`.
     - `payment_terms_score`: lookup table (`Net 60` > `Net 45` > `Net 30` > `Net 15` > `Advance`).
     - `performance_score`: supplier `delivery_performance_score` & `quality_rating`.
   - Outputs `weighted_total_score` (0-100), deterministic `rank` (1..N), and exact breakdown JSON.
2. **Route & UI Connection:** Exposed via `POST /api/v1/workflows/{id}/recalculate` so UI weight sliders immediately re-rank suppliers deterministically without re-calling the LLM.

## Verification Gate
- Unit test verifies shifting `delivery` weight to `60%` causes a faster slightly costlier supplier to overtake a slow cheaper supplier deterministically.
