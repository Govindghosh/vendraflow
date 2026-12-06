from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.extraction import ExtractedQuotationSchema

TWO_PLACES = Decimal("0.01")


def _q2(val: Decimal) -> Decimal:
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


class ScoringWeightsConfig(BaseModel):
    cost: Decimal = Field(default=Decimal("35"), ge=0, le=100)
    delivery: Decimal = Field(default=Decimal("20"), ge=0, le=100)
    availability: Decimal = Field(default=Decimal("15"), ge=0, le=100)
    payment_terms: Decimal = Field(default=Decimal("15"), ge=0, le=100)
    performance: Decimal = Field(default=Decimal("15"), ge=0, le=100)

    def normalized(self) -> dict[str, Decimal]:
        total = (
            self.cost + self.delivery + self.availability + self.payment_terms + self.performance
        )
        if total <= 0:
            return {
                "cost": Decimal("0.35"),
                "delivery": Decimal("0.20"),
                "availability": Decimal("0.15"),
                "payment_terms": Decimal("0.15"),
                "performance": Decimal("0.15"),
            }
        return {
            "cost": self.cost / total,
            "delivery": self.delivery / total,
            "availability": self.availability / total,
            "payment_terms": self.payment_terms / total,
            "performance": self.performance / total,
        }


def compute_quotation_financials(
    extracted: ExtractedQuotationSchema,
    *,
    pr_estimated_budget: Decimal | None = None,
) -> dict[str, Any]:
    """Compute exact Decimal financial totals; never rely on LLM arithmetic."""
    line_breakdowns: list[dict[str, Any]] = []
    subtotal = Decimal("0.00")
    total_tax = Decimal("0.00")

    for item in extracted.line_items:
        qty = Decimal(str(item.quantity))
        unit_price = Decimal(str(item.unit_price))
        tax_pct = Decimal(str(item.tax_rate_percent))
        line_total = _q2(qty * unit_price)
        tax_amount = _q2(line_total * (tax_pct / Decimal("100")))
        subtotal += line_total
        total_tax += tax_amount
        line_breakdowns.append(
            {
                "product_name": item.product_name,
                "quantity": str(qty),
                "unit_price": str(_q2(unit_price)),
                "tax_rate_percent": str(tax_pct),
                "line_total": str(line_total),
                "tax_amount": str(tax_amount),
                "availability_status": item.availability_status,
            }
        )

    shipping = _q2(Decimal(str(extracted.shipping_cost)))
    discount = _q2(Decimal(str(extracted.discount_amount)))
    grand_total = _q2(max(Decimal("0.00"), subtotal + total_tax + shipping - discount))

    variance_vs_budget: Decimal | None = None
    estimated_savings: Decimal | None = None
    within_budget: bool | None = None
    if pr_estimated_budget is not None:
        budget = _q2(Decimal(str(pr_estimated_budget)))
        variance_vs_budget = _q2(grand_total - budget)
        estimated_savings = _q2(max(Decimal("0.00"), budget - grand_total))
        within_budget = grand_total <= budget

    return {
        "currency": extracted.currency,
        "subtotal": str(_q2(subtotal)),
        "total_tax": str(_q2(total_tax)),
        "shipping_cost": str(shipping),
        "discount_amount": str(discount),
        "grand_total": str(grand_total),
        "variance_vs_budget": str(variance_vs_budget) if variance_vs_budget is not None else None,
        "estimated_savings": str(estimated_savings) if estimated_savings is not None else None,
        "within_budget": within_budget,
        "line_breakdowns": line_breakdowns,
    }


def _payment_terms_score(terms: str | None) -> Decimal:
    if not terms:
        return Decimal("45.00")
    t = terms.lower()
    if "net 60" in t:
        return Decimal("100.00")
    if "net 45" in t:
        return Decimal("90.00")
    if "net 30" in t:
        return Decimal("80.00")
    if "net 15" in t:
        return Decimal("60.00")
    if "advance" in t or "cod" in t or "prepaid" in t:
        return Decimal("25.00")
    return Decimal("65.00")


def score_and_rank_quotations(
    candidates: list[dict[str, Any]],
    weights: ScoringWeightsConfig | None = None,
) -> list[dict[str, Any]]:
    """Deterministically score & rank supplier quotations across 5 weighted criteria.

    Each candidate dict expects:
      quotation_id, supplier_id, supplier_name, grand_total (Decimal/str),
      delivery_lead_days (int | None), line_items (list[dict]),
      payment_terms (str | None), delivery_performance_score (Decimal/str),
      quality_rating (Decimal/str), prompt_injection_detected (bool).
    """
    if not candidates:
        return []

    w = (weights or ScoringWeightsConfig()).normalized()
    totals = [max(Decimal("0.01"), Decimal(str(c["grand_total"]))) for c in candidates]
    min_total = min(totals)

    leads = [int(c["delivery_lead_days"] or 30) for c in candidates]
    min_lead = min(max(1, ld) for ld in leads)

    scored: list[dict[str, Any]] = []
    for cand in candidates:
        g_total = max(Decimal("0.01"), Decimal(str(cand["grand_total"])))
        cost_score = _q2(min(Decimal("100.00"), (min_total / g_total) * Decimal("100")))

        lead_days = max(1, int(cand["delivery_lead_days"] or 30))
        delivery_score = _q2(
            min(Decimal("100.00"), (Decimal(min_lead) / Decimal(lead_days)) * Decimal("100"))
        )

        lines = cand.get("line_items") or []
        if lines:
            avail_points = Decimal("0")
            for ln in lines:
                status = str(ln.get("availability_status", "in_stock")).lower()
                if status == "in_stock":
                    avail_points += Decimal("100")
                elif status == "limited":
                    avail_points += Decimal("65")
                elif status == "unknown":
                    avail_points += Decimal("50")
                else:
                    avail_points += Decimal("20")
            availability_score = _q2(avail_points / Decimal(len(lines)))
        else:
            availability_score = Decimal("50.00")

        terms_score = _payment_terms_score(cand.get("payment_terms"))

        deliv_perf = Decimal(str(cand.get("delivery_performance_score", "85.00")))
        qual_pct = (Decimal(str(cand.get("quality_rating", "4.00"))) / Decimal("5")) * Decimal(
            "100"
        )
        performance_score = _q2((deliv_perf * Decimal("0.5")) + (qual_pct * Decimal("0.5")))

        weighted_total = _q2(
            cost_score * w["cost"]
            + delivery_score * w["delivery"]
            + availability_score * w["availability"]
            + terms_score * w["payment_terms"]
            + performance_score * w["performance"]
        )

        scored.append(
            {
                **cand,
                "grand_total": str(_q2(Decimal(str(cand["grand_total"])))),
                "criteria_scores": {
                    "cost": str(cost_score),
                    "delivery": str(delivery_score),
                    "availability": str(availability_score),
                    "payment_terms": str(terms_score),
                    "performance": str(performance_score),
                },
                "weighted_score": str(weighted_total),
            }
        )

    scored.sort(
        key=lambda row: (
            Decimal(row["weighted_score"]),
            -Decimal(row["grand_total"]),
        ),
        reverse=True,
    )
    for idx, row in enumerate(scored, start=1):
        row["rank"] = idx
    return scored
