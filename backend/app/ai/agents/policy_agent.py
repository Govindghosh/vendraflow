from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.gateway import LLMGateway
from app.ai.tool_guard import ToolExecutionContext
from app.ai.tools import invoke_tool


class PolicyVerificationSchema(BaseModel):
    compliance_status: Literal["compliant", "warning", "non_compliant"]
    summary: str = Field(..., min_length=5, max_length=1200)
    findings: list[str] = Field(default_factory=list)
    cited_documents: list[str] = Field(default_factory=list)


POLICY_AGENT_SYSTEM_PROMPT = (
    "You are VendraFlow's Procurement Policy Verification Agent. Evaluate the purchase request "
    "budget, supplier payment terms, and delivery timelines strictly against the retrieved "
    "organizational policy excerpts. Cite supporting document titles and sections explicitly."
)


async def run_policy_verification_agent(
    *,
    db: Session,
    ctx: ToolExecutionContext,
    pr_title: str,
    estimated_budget: Decimal,
    quotations_summary: list[dict[str, Any]],
) -> dict[str, Any]:
    """Run Policy Verification Agent calling search_procurement_policies tool with citations."""
    tool_res = await invoke_tool(
        db,
        "search_procurement_policies",
        {
            "query": (
                f"approval threshold budget {estimated_budget} payment terms lead time "
                f"procurement policy {pr_title}"
            ),
            "top_k": 5,
        },
        ctx,
    )
    citations = tool_res["citations"]

    def _mock_policy_eval() -> PolicyVerificationSchema:
        findings: list[str] = []
        status: Literal["compliant", "warning", "non_compliant"] = "compliant"

        if estimated_budget > Decimal("25000"):
            findings.append(
                "Estimated budget exceeds $25,000 threshold; requires Approver/Finance sign-off."
            )
            status = "warning"

        for q in quotations_summary:
            pay = str(q.get("payment_terms") or "").lower()
            if "advance" in pay or "prepaid" in pay:
                findings.append(
                    f"Quotation '{q['file_name']}' uses '{q.get('payment_terms')}' "
                    "which deviates from standard Net 30 terms."
                )
                status = "non_compliant" if status == "compliant" else status
            if q.get("prompt_injection_detected"):
                findings.append(
                    f"Security Flag: Quotation '{q['file_name']}' attempted prompt injection "
                    "and was quarantined."
                )
                status = "warning" if status == "compliant" else status

        if not citations:
            findings.append("No matching organizational policy chunks found in Knowledge Base.")
            if status == "compliant":
                status = "warning"

        cited_titles = list(
            dict.fromkeys(
                f"{c['document_title']} ({c['section_title']}, p.{c['page_number']})"
                for c in citations
            )
        )
        summary = (
            f"Evaluated against {len(citations)} retrieved policy chunk(s). "
            + (" ".join(findings) if findings else "All quotations comply with retrieved policies.")
        )
        return PolicyVerificationSchema(
            compliance_status=status,
            summary=summary[:1200],
            findings=findings or ["Meets standard procurement policy checks."],
            cited_documents=cited_titles,
        )

    context_text = "\n".join(
        f"- [{c['document_title']} | {c['section_title']} p.{c['page_number']}]: {c['excerpt']}"
        for c in citations
    )
    gateway = LLMGateway()
    res = await gateway.generate_structured(
        db=db,
        organization_id=ctx.organization_id,
        workflow_run_id=ctx.workflow_run_id,
        agent_name="policy_verification",
        system_prompt=POLICY_AGENT_SYSTEM_PROMPT,
        user_prompt=(
            f"PR: {pr_title} | Budget: ${estimated_budget}\n"
            f"Quotes: {len(quotations_summary)}\n"
            f"Policies:\n{context_text or 'No policy excerpts retrieved.'}"
        ),
        response_schema=PolicyVerificationSchema,
        mock_factory=_mock_policy_eval,
        prompt_version="policy-v1",
        tool_calls_meta=[
            {"tool_name": "search_procurement_policies", "status": "success", "arg_keys": ["query"]}
        ],
    )
    return {
        "compliance_status": res.data.compliance_status,
        "summary": res.data.summary,
        "findings": res.data.findings,
        "cited_documents": res.data.cited_documents,
        "citations": citations,
    }
