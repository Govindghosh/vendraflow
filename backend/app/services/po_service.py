from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.constants import PO_AND_WORKFLOW_PAGE_SIZE
from app.core.exceptions import HITLApprovalRequiredError, NotFoundError, StateTransitionError
from app.models.purchase_order import (
    HITLDecision,
    HITLReview,
    POLineItem,
    POStatus,
    PurchaseOrder,
)
from app.models.purchase_request import PRStatus, PRStatusHistory
from app.models.user import User
from app.models.workflow import WorkflowRun, WorkflowRunStatus, WorkflowStep, WorkflowStepStatus
from app.repositories.base import TenantRepository
from app.repositories.pr_repo import PurchaseRequestRepository
from app.repositories.quotation_repo import QuotationRepository
from app.repositories.supplier_repo import SupplierRepository
from app.repositories.workflow_repo import WorkflowRepository
from app.schemas.extraction import ExtractedQuotationSchema
from app.services.pricing_engine import compute_quotation_financials


class PurchaseOrderRepository(TenantRepository[PurchaseOrder]):
    """Tenant-enforced repository for immutable PurchaseOrders."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, PurchaseOrder)

    def list_orders(
        self,
        organization_id: UUID | None,
        *,
        status: POStatus | None = None,
        supplier_id: UUID | None = None,
        page: int = 1,
        page_size: int = PO_AND_WORKFLOW_PAGE_SIZE,
        allow_cross_tenant: bool = False,
    ) -> tuple[list[PurchaseOrder], int]:
        stmt = self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant).options(
            selectinload(PurchaseOrder.line_items)
        )
        c_stmt = select(func.count()).select_from(PurchaseOrder)
        if organization_id is not None:
            c_stmt = c_stmt.where(PurchaseOrder.organization_id == organization_id)

        if status is not None:
            stmt = stmt.where(PurchaseOrder.status == status)
            c_stmt = c_stmt.where(PurchaseOrder.status == status)
        if supplier_id is not None:
            stmt = stmt.where(PurchaseOrder.supplier_id == supplier_id)
            c_stmt = c_stmt.where(PurchaseOrder.supplier_id == supplier_id)

        total = int(self.db.execute(c_stmt).scalar_one())
        offset = max(0, (page - 1) * page_size)
        items = list(
            self.db.execute(
                stmt.order_by(PurchaseOrder.issued_at.desc()).offset(offset).limit(page_size)
            )
            .scalars()
            .all()
        )
        return items, total

    def get_detail(
        self,
        organization_id: UUID | None,
        po_id: UUID,
        allow_cross_tenant: bool = False,
    ) -> PurchaseOrder | None:
        stmt = (
            self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
            .where(PurchaseOrder.id == po_id)
            .options(selectinload(PurchaseOrder.line_items))
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def count_org_pos(self, organization_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(PurchaseOrder)
            .where(PurchaseOrder.organization_id == organization_id)
        )
        return int(self.db.execute(stmt).scalar_one())


def finalize_purchase_order(
    db: Session,
    *,
    organization_id: UUID,
    approver: User,
    workflow_run_id: UUID,
    selected_quotation_id: UUID | None = None,
    hitl_review: HITLReview | None = None,
) -> PurchaseOrder:
    """Generate an immutable Purchase Order strictly after verified HITL approval."""
    run: WorkflowRun | None = WorkflowRepository(db).get_detail(organization_id, workflow_run_id)
    if run is None:
        raise NotFoundError("Workflow run not found.")

    if hitl_review is None:
        hitl_review = db.execute(
            select(HITLReview)
            .where(
                HITLReview.organization_id == organization_id,
                HITLReview.workflow_run_id == run.id,
                HITLReview.decision.in_([HITLDecision.APPROVED, HITLDecision.CORRECTED]),
            )
            .order_by(HITLReview.created_at.desc())
        ).scalar_one_or_none()

    if hitl_review is None or hitl_review.decision == HITLDecision.REJECTED:
        raise HITLApprovalRequiredError(
            "An authorized HITL approval record is required before finalizing a Purchase Order."
        )

    existing_po = db.execute(
        select(PurchaseOrder).where(
            PurchaseOrder.organization_id == organization_id,
            PurchaseOrder.purchase_request_id == run.purchase_request_id,
        )
    ).scalar_one_or_none()
    if existing_po is not None:
        raise StateTransitionError("A Purchase Order has already been issued for this request.")

    pr = PurchaseRequestRepository(db).get_detail_by_id(organization_id, run.purchase_request_id)
    if pr is None:
        raise NotFoundError("Associated purchase request not found.")

    rec = run.final_recommendation_json or {}
    q_id = selected_quotation_id or hitl_review.selected_quotation_id
    if q_id is None and rec.get("recommended_quotation_id"):
        q_id = UUID(str(rec["recommended_quotation_id"]))
    if q_id is None:
        raise NotFoundError("No selected quotation specified for Purchase Order.")

    quotation = QuotationRepository(db).get_with_lines(organization_id, q_id)
    if quotation is None:
        raise NotFoundError("Selected quotation not found.")

    supplier = SupplierRepository(db).get_by_id(organization_id, quotation.supplier_id)
    if supplier is None:
        raise NotFoundError("Supplier not found.")

    extracted = ExtractedQuotationSchema.model_validate(quotation.extracted_payload)
    totals = compute_quotation_financials(
        extracted, pr_estimated_budget=Decimal(str(pr.estimated_budget))
    )

    po_repo = PurchaseOrderRepository(db)
    seq = po_repo.count_org_pos(organization_id) + 1
    po_number = f"PO-{seq:04d}"
    now = datetime.now(UTC)

    all_reviews = list(
        db.execute(
            select(HITLReview)
            .where(
                HITLReview.organization_id == organization_id,
                HITLReview.workflow_run_id == run.id,
            )
            .order_by(HITLReview.created_at.asc())
        )
        .scalars()
        .all()
    )

    snapshot = {
        "po_number": po_number,
        "issued_at": now.isoformat(),
        "purchase_request": {
            "id": str(pr.id),
            "pr_number": pr.pr_number,
            "title": pr.title,
            "department": pr.department,
            "estimated_budget": str(pr.estimated_budget),
        },
        "supplier_snapshot": {
            "id": str(supplier.id),
            "name": supplier.name,
            "code": supplier.code,
            "contact_name": supplier.contact_name,
            "contact_email": supplier.contact_email,
            "payment_terms": extracted.payment_terms or supplier.payment_terms,
            "delivery_lead_days": extracted.delivery_lead_days or supplier.default_lead_time_days,
        },
        "approved_quotation": {
            "id": str(quotation.id),
            "file_name": quotation.file_name,
            "file_hash_sha256": quotation.file_hash_sha256,
            "extraction_status": str(quotation.extraction_status),
            "prompt_injection_detected": quotation.prompt_injection_detected,
            "extracted_payload": quotation.extracted_payload,
        },
        "pricing_breakdown": totals,
        "approval_history": [
            {
                "review_id": str(rev.id),
                "reviewer_id": str(rev.reviewer_id),
                "decision": rev.decision.value,
                "comments": rev.comments,
                "corrections": rev.corrections_json,
                "created_at": rev.created_at.isoformat(),
            }
            for rev in all_reviews
        ],
        "approved_by": {
            "id": str(approver.id),
            "full_name": approver.full_name,
            "role": approver.role.value,
        },
        "policy_references": rec.get("policy_citations", []),
    }

    po = PurchaseOrder(
        organization_id=organization_id,
        po_number=po_number,
        purchase_request_id=pr.id,
        workflow_run_id=run.id,
        supplier_id=supplier.id,
        approved_quotation_id=quotation.id,
        hitl_review_id=hitl_review.id,
        approved_by=approver.id,
        status=POStatus.ISSUED,
        subtotal=Decimal(totals["subtotal"]),
        tax_amount=Decimal(totals["total_tax"]),
        shipping_cost=Decimal(totals["shipping_cost"]),
        discount_amount=Decimal(totals["discount_amount"]),
        grand_total=Decimal(totals["grand_total"]),
        currency=totals["currency"],
        immutable_snapshot=snapshot,
        issued_at=now,
    )
    db.add(po)
    db.flush()

    for line in totals["line_breakdowns"]:
        db.add(
            POLineItem(
                organization_id=organization_id,
                purchase_order_id=po.id,
                product_name=line["product_name"],
                quantity=Decimal(line["quantity"]),
                unit_price=Decimal(line["unit_price"]),
                tax_rate_percent=Decimal(line["tax_rate_percent"]),
                line_total=Decimal(line["line_total"]),
                tax_amount=Decimal(line["tax_amount"]),
            )
        )

    prev_status = pr.status
    pr.status = PRStatus.PO_ISSUED
    pr.reviewer_id = approver.id
    db.add(
        PRStatusHistory(
            organization_id=organization_id,
            purchase_request_id=pr.id,
            from_status=prev_status.value,
            to_status=PRStatus.PO_ISSUED.value,
            changed_by=approver.id,
            comment=f"Immutable Purchase Order {po_number} issued after HITL approval.",
        )
    )

    run.status = WorkflowRunStatus.COMPLETED
    run.current_stage = "completed"
    run.completed_at = now
    hitl_step = db.execute(
        select(WorkflowStep).where(
            WorkflowStep.workflow_run_id == run.id,
            WorkflowStep.stage_name == "hitl_approval",
        )
    ).scalar_one_or_none()
    if hitl_step is not None:
        hitl_step.status = WorkflowStepStatus.COMPLETED
        hitl_step.attempt_count = max(1, hitl_step.attempt_count)
        hitl_step.output_json = {
            "decision": hitl_review.decision.value,
            "po_id": str(po.id),
            "po_number": po_number,
        }
        hitl_step.completed_at = now

    db.commit()
    return po_repo.get_detail(organization_id, po.id)  # type: ignore[return-value]
