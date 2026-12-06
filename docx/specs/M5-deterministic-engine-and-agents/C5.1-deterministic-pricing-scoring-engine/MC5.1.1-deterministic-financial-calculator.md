# MC5.1.1 - Deterministic Financial Calculator (Decimal Math)

**Module:** M5-deterministic-engine-and-agents | **Chunk:** C5.1-deterministic-pricing-scoring-engine

## 6-Layer Lifecycle Specification
1. **Service (`backend/app/services/pricing_engine.py`):**
   - Pure Python `decimal.Decimal` (`ROUND_HALF_UP`, 2 decimal places for money, 3 for qty):
     - Per line item: `line_total = qty * unit_price`, `tax_amount = line_total * (tax_rate_percent / 100)`.
     - Quotation totals: `subtotal = sum(line_total)`, `total_tax = sum(tax_amount)`, `grand_total = subtotal + total_tax + shipping_cost - discount_amount`.
     - Budget metrics: `variance_vs_budget = grand_total - pr_estimated_budget`, `estimated_savings = max(Decimal("0.00"), pr_estimated_budget - grand_total)`, `budget_utilization_pct`.
   - Zero LLM involvement in any arithmetic.
2. **Cross-Module Connections:** Called by `quotation_service` (`M4`), LangGraph Stage 3 (`MC5.3.2`), HITL correction recalculation (`MC6.1.1`), and PO snapshot generation (`MC6.2.1`).

## Verification Gate
- Unit tests verify exact Decimal precision across multi-line quotes, discounts, freight, taxes, and zero floating-point drift.
