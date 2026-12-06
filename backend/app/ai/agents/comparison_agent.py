from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.gateway import LLMGateway
from app.ai.tool_guard import ToolExecutionContext
from app.ai.tools import invoke_tool
from app.services.pricing_engine import ScoringWeightsConfig, score_and_rank_quotations


class ComparisonRationaleSchema(BaseModel):
    executive_summary: str = Field(..., min_length=10, max_length=1500)
    tradeoffs: list[str] = Field(default_factory=list)


COMPARISON_SYSTEM_PROMPT = (
    "You are VendraFlow's Supplier Comparison Agent. You receive a DETERMINISTICALLY computed "
    "and ranked supplier scorecard. NEVER modify prices, totals, or ranks. Explain why the #1 "
    "ranked supplier wins using cost, lead time, availability, payment terms, and supplier rating."
)


async def run_supplier_comparison_agent(
    *,
    db: Session,
    ctx: ToolExecutionContext,
    quotations_data: list[dict[str, Any]],
    weights: ScoringWeightsConfig,
) -> dict[str, Any]:
    """Fetch authorized suppliers via tool, score deterministically, and generate rationale."""
    supplier_ids = [q["supplier_id"] for q in quotations_data]
    sup_res = await invoke_tool(
        db,
        "get_authorized_suppliers",
        {"supplier_ids": supplier_ids},
        ctx,
    )
    sup_map = {s["id"]: s for s in sup_res["suppliers"]}

    candidates: list[dict[str, Any]] = []
    for q in quotations_data:
        s_info = sup_map.get(str(q["supplier_id"]), {})
        candidates.append(
            {
                "quotation_id": str(q["quotation_id"]),
                "supplier_id": str(q["supplier_id"]),
                "supplier_name": s_info.get("name", "Authorized Supplier"),
                "file_name": q["file_name"],
                "grand_total": q["grand_total"],
                "subtotal": q["subtotal"],
                "total_tax": q["total_tax"],
                "variance_vs_budget": q.get("variance_vs_budget"),
                "estimated_savings": q.get("estimated_savings"),
                "delivery_lead_days": q.get("delivery_lead_days")
                or s_info.get("default_lead_time_days", 14),
                "payment_terms": q.get("payment_terms") or s_info.get("payment_terms", "Net 30"),
                "line_items": q.get("line_items", []),
                "delivery_performance_score": s_info.get("delivery_performance_score", "85.00"),
                "quality_rating": s_info.get("quality_rating", "4.00"),
                "risk_level": s_info.get("risk_level", "low"),
                "prompt_injection_detected": q.get("prompt_injection_detected", False),
            }
        )

    ranked = score_and_rank_quotations(candidates, weights=weights)
    winner = ranked[0] if ranked else None

    def _mock_rationale() -> ComparisonRationaleSchema:
        if not winner:
            return ComparisonRationaleSchema(
                executive_summary="No quotations available for comparison.",
                tradeoffs=[],
            )
        summary = (
            f"Recommended supplier: {winner['supplier_name']} (Rank #1, deterministic score "
            f"{winner['weighted_score']}/100, grand total ${winner['grand_total']}, "
            f"lead time {winner['delivery_lead_days']} days, terms {winner['payment_terms']})."
        )
        tradeoffs = [
            f"Rank #{r['rank']} {r['supplier_name']}: ${r['grand_total']} | "
            f"{r['delivery_lead_days']}d | score {r['weighted_score']}"
            + (" [INJECTION FLAGGED - IGNORED]" if r["prompt_injection_detected"] else "")
            for r in ranked
        ]
        return ComparisonRationaleSchema(executive_summary=summary, tradeoffs=tradeoffs)

    scorecard_text = "\n".join(
        f"Rank #{r['rank']} | {r['supplier_name']} | Total: ${r['grand_total']} | "
        f"Lead: {r['delivery_lead_days']}d | Score: {r['weighted_score']}"
        for r in ranked
    )
    gateway = LLMGateway()
    rationale_res = await gateway.generate_structured(
        db=db,
        organization_id=ctx.organization_id,
        workflow_run_id=ctx.workflow_run_id,
        agent_name="supplier_comparison",
        system_prompt=COMPARISON_SYSTEM_PROMPT,
        user_prompt=f"Deterministic Scorecard:\n{scorecard_text}",
        response_schema=ComparisonRationaleSchema,
        mock_factory=_mock_rationale,
        prompt_version="comparison-v1",
        tool_calls_meta=[
            {
                "tool_name": "get_authorized_suppliers",
                "status": "success",
                "arg_keys": ["supplier_ids"],
            }
        ],
    )

    return {
        "ranked_quotations": ranked,
        "recommended_quotation_id": winner["quotation_id"] if winner else None,
        "recommended_supplier_id": winner["supplier_id"] if winner else None,
        "rationale": rationale_res.data.executive_summary,
        "tradeoffs": rationale_res.data.tradeoffs,
    }
