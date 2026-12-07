from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.tool_guard import GuardedToolSpec, ToolExecutionContext, execute_guarded_tool
from app.core.constants import AI_TOOL_SUPPLIERS_LIMIT
from app.core.exceptions import NotFoundError
from app.models.user import UserRole
from app.repositories.pr_repo import PurchaseRequestRepository
from app.repositories.quotation_repo import QuotationRepository
from app.repositories.supplier_repo import SupplierRepository
from app.schemas.extraction import ExtractedQuotationSchema
from app.services.pricing_engine import compute_quotation_financials
from app.services.rag_service import retrieve_policy_chunks

ALL_ORG_ROLES = frozenset(
    {
        UserRole.SUPER_ADMIN,
        UserRole.ORG_ADMIN,
        UserRole.PROCUREMENT_MANAGER,
        UserRole.EMPLOYEE,
        UserRole.APPROVER,
    }
)
PO_PREP_ROLES = frozenset(
    {
        UserRole.SUPER_ADMIN,
        UserRole.ORG_ADMIN,
        UserRole.PROCUREMENT_MANAGER,
        UserRole.APPROVER,
    }
)


class GetAuthorizedSuppliersInput(BaseModel):
    category: str | None = Field(default=None, max_length=120)
    supplier_ids: list[UUID] = Field(default_factory=list)


class SearchProcurementPoliciesInput(BaseModel):
    query: str = Field(..., min_length=2, max_length=600)
    top_k: int = Field(default=5, ge=1, le=10)


class PrepareDraftPOInput(BaseModel):
    purchase_request_id: UUID
    selected_quotation_id: UUID
    policy_citations: list[str] = Field(default_factory=list)
    commit_final_po: bool = False


async def _handle_get_authorized_suppliers(
    db: Session, ctx: ToolExecutionContext, args: GetAuthorizedSuppliersInput
) -> dict[str, Any]:
    repo = SupplierRepository(db)
    if args.supplier_ids:
        rows = [
            s
            for s in repo.get_many_by_ids(ctx.organization_id, args.supplier_ids)
            if s.is_active
        ]
    else:
        rows, _ = repo.search_suppliers(
            ctx.organization_id,
            category=args.category,
            is_active=True,
            page=1,
            page_size=AI_TOOL_SUPPLIERS_LIMIT,
        )
    return {
        "suppliers": [
            {
                "id": str(s.id),
                "name": s.name,
                "code": s.code,
                "payment_terms": s.payment_terms,
                "default_lead_time_days": s.default_lead_time_days,
                "delivery_performance_score": str(s.delivery_performance_score),
                "quality_rating": str(s.quality_rating),
                "risk_level": s.risk_level.value,
            }
            for s in rows
        ]
    }


async def _handle_search_procurement_policies(
    db: Session, ctx: ToolExecutionContext, args: SearchProcurementPoliciesInput
) -> dict[str, Any]:
    hits = await retrieve_policy_chunks(
        db,
        organization_id=ctx.organization_id,
        query=args.query,
        top_k=args.top_k,
    )
    return {
        "citations": [
            {
                "chunk_id": str(h.chunk_id),
                "document_id": str(h.document_id),
                "document_title": h.document_title,
                "doc_type": h.doc_type,
                "section_title": h.section_title,
                "page_number": h.page_number,
                "excerpt": h.content[:280],
                "rrf_score": h.rrf_score,
            }
            for h in hits
        ]
    }


async def _handle_prepare_draft_po(
    db: Session, ctx: ToolExecutionContext, args: PrepareDraftPOInput
) -> dict[str, Any]:
    pr = PurchaseRequestRepository(db).get_detail_by_id(
        ctx.organization_id, args.purchase_request_id
    )
    if pr is None:
        raise NotFoundError("Purchase request not found for draft PO preparation.")

    quotation = QuotationRepository(db).get_with_lines(
        ctx.organization_id, args.selected_quotation_id
    )
    if quotation is None or quotation.purchase_request_id != pr.id:
        raise NotFoundError("Selected quotation not found for this purchase request.")

    supplier = SupplierRepository(db).get_by_id(ctx.organization_id, quotation.supplier_id)
    if supplier is None:
        raise NotFoundError("Authorized supplier not found.")

    extracted = ExtractedQuotationSchema.model_validate(quotation.extracted_payload)
    totals = compute_quotation_financials(
        extracted, pr_estimated_budget=Decimal(str(pr.estimated_budget))
    )

    draft_payload = {
        "status": "awaiting_human_confirmation",
        "purchase_request_id": str(pr.id),
        "pr_number": pr.pr_number,
        "supplier_id": str(supplier.id),
        "supplier_name": supplier.name,
        "selected_quotation_id": str(quotation.id),
        "currency": totals["currency"],
        "subtotal": totals["subtotal"],
        "total_tax": totals["total_tax"],
        "shipping_cost": totals["shipping_cost"],
        "discount_amount": totals["discount_amount"],
        "grand_total": totals["grand_total"],
        "estimated_savings": totals["estimated_savings"],
        "line_items": totals["line_breakdowns"],
        "policy_citations": args.policy_citations,
        "requires_human_confirmation": True,
    }
    if args.commit_final_po and not ctx.human_confirmed:
        # Guarded doubly: prepare_draft_po never creates a PO without explicit human confirmation.
        draft_payload["commit_blocked_reason"] = "Human approval required before finalizing PO."
    return draft_payload


GET_AUTHORIZED_SUPPLIERS_TOOL = GuardedToolSpec(
    name="get_authorized_suppliers",
    description="Retrieve tenant-isolated active supplier profiles and ratings.",
    input_schema=GetAuthorizedSuppliersInput,
    allowed_roles=ALL_ORG_ROLES,
    mutates_data=False,
    handler=_handle_get_authorized_suppliers,
)

SEARCH_PROCUREMENT_POLICIES_TOOL = GuardedToolSpec(
    name="search_procurement_policies",
    description="Hybrid RAG search over organization procurement policies returning citations.",
    input_schema=SearchProcurementPoliciesInput,
    allowed_roles=ALL_ORG_ROLES,
    mutates_data=False,
    handler=_handle_search_procurement_policies,
)

PREPARE_DRAFT_PO_TOOL = GuardedToolSpec(
    name="prepare_draft_po",
    description="Prepare validated deterministic draft Purchase Order awaiting HITL confirmation.",
    input_schema=PrepareDraftPOInput,
    allowed_roles=PO_PREP_ROLES,
    mutates_data=False,
    handler=_handle_prepare_draft_po,
)

FINALIZE_PO_TOOL_SPEC = GuardedToolSpec(
    name="commit_purchase_order",
    description="Data-modifying tool gated behind explicit human_confirmed=True.",
    input_schema=PrepareDraftPOInput,
    allowed_roles=frozenset({UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.APPROVER}),
    mutates_data=True,
    handler=_handle_prepare_draft_po,
)

TOOL_REGISTRY: dict[str, GuardedToolSpec[Any]] = {
    GET_AUTHORIZED_SUPPLIERS_TOOL.name: GET_AUTHORIZED_SUPPLIERS_TOOL,
    SEARCH_PROCUREMENT_POLICIES_TOOL.name: SEARCH_PROCUREMENT_POLICIES_TOOL,
    PREPARE_DRAFT_PO_TOOL.name: PREPARE_DRAFT_PO_TOOL,
    FINALIZE_PO_TOOL_SPEC.name: FINALIZE_PO_TOOL_SPEC,
}


async def invoke_tool(
    db: Session,
    tool_name: str,
    raw_args: dict[str, Any],
    ctx: ToolExecutionContext,
) -> dict[str, Any]:
    spec = TOOL_REGISTRY[tool_name]
    return await execute_guarded_tool(db, spec, raw_args, ctx)
