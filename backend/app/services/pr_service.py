from uuid import UUID

from sqlalchemy.orm import Session

from app.core.constants import DEFAULT_PAGE_SIZE
from app.core.exceptions import ForbiddenError, NotFoundError, StateTransitionError
from app.models.purchase_request import (
    PRLineItem,
    PRPriority,
    PRStatus,
    PRStatusHistory,
    PurchaseRequest,
)
from app.models.user import User, UserRole
from app.repositories.pr_repo import PurchaseRequestRepository
from app.schemas.purchase_request import PRCreate, PRUpdate

ALLOWED_TRANSITIONS: dict[PRStatus, set[PRStatus]] = {
    PRStatus.DRAFT: {PRStatus.SUBMITTED},
    PRStatus.SUBMITTED: {PRStatus.UNDER_REVIEW, PRStatus.REJECTED},
    PRStatus.UNDER_REVIEW: {PRStatus.AI_PROCESSING, PRStatus.APPROVED, PRStatus.REJECTED},
    PRStatus.AI_PROCESSING: {PRStatus.AWAITING_HITL, PRStatus.UNDER_REVIEW},
    PRStatus.AWAITING_HITL: {PRStatus.APPROVED, PRStatus.REJECTED},
    PRStatus.APPROVED: {PRStatus.PO_ISSUED},
    PRStatus.REJECTED: set(),
    PRStatus.PO_ISSUED: set(),
}


def _employee_requester_filter(user: User) -> UUID | None:
    return user.id if user.role == UserRole.EMPLOYEE else None


def list_purchase_requests(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID | None,
    allow_cross_tenant: bool = False,
    status: PRStatus | None = None,
    priority: PRPriority | None = None,
    department: str | None = None,
    q: str | None = None,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
) -> tuple[list[PurchaseRequest], int]:
    repo = PurchaseRequestRepository(db)
    return repo.search_prs(
        organization_id,
        requester_id=_employee_requester_filter(current_user),
        status=status,
        priority=priority,
        department=department,
        q=q,
        page=page,
        page_size=page_size,
        allow_cross_tenant=allow_cross_tenant,
    )


def get_purchase_request_detail(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID | None,
    pr_id: UUID,
    allow_cross_tenant: bool = False,
) -> PurchaseRequest:
    repo = PurchaseRequestRepository(db)
    pr = repo.get_detail_by_id(
        organization_id,
        pr_id,
        requester_id=_employee_requester_filter(current_user),
        allow_cross_tenant=allow_cross_tenant,
    )
    if pr is None:
        raise NotFoundError("Purchase request not found.")
    return pr


def create_purchase_request(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    payload: PRCreate,
) -> PurchaseRequest:
    repo = PurchaseRequestRepository(db)
    seq = repo.count_org_prs(organization_id) + 1
    pr_number = f"PR-{seq:04d}"

    initial_status = PRStatus.SUBMITTED if payload.submit_immediately else PRStatus.DRAFT
    pr = PurchaseRequest(
        organization_id=organization_id,
        pr_number=pr_number,
        requester_id=current_user.id,
        title=payload.title.strip(),
        department=payload.department.strip(),
        priority=payload.priority,
        estimated_budget=payload.estimated_budget,
        currency=payload.currency.strip().upper(),
        expected_delivery_date=payload.expected_delivery_date,
        justification=payload.justification.strip(),
        supporting_notes=payload.supporting_notes.strip(),
        supporting_docs=[d.model_dump(mode="json") for d in payload.supporting_docs],
        status=initial_status,
    )
    db.add(pr)
    db.flush()

    for item in payload.line_items:
        db.add(
            PRLineItem(
                organization_id=organization_id,
                purchase_request_id=pr.id,
                item_name=item.item_name.strip(),
                sku_or_spec=item.sku_or_spec.strip(),
                quantity=item.quantity,
                unit=item.unit.strip(),
                target_unit_price=item.target_unit_price,
            )
        )

    db.add(
        PRStatusHistory(
            organization_id=organization_id,
            purchase_request_id=pr.id,
            from_status=None,
            to_status=PRStatus.DRAFT.value,
            changed_by=current_user.id,
            comment="Purchase request created.",
        )
    )
    if payload.submit_immediately:
        db.add(
            PRStatusHistory(
                organization_id=organization_id,
                purchase_request_id=pr.id,
                from_status=PRStatus.DRAFT.value,
                to_status=PRStatus.SUBMITTED.value,
                changed_by=current_user.id,
                comment="Submitted immediately upon creation.",
            )
        )

    db.commit()
    return get_purchase_request_detail(
        db, current_user=current_user, organization_id=organization_id, pr_id=pr.id
    )


def update_draft_purchase_request(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    pr_id: UUID,
    payload: PRUpdate,
) -> PurchaseRequest:
    pr = get_purchase_request_detail(
        db, current_user=current_user, organization_id=organization_id, pr_id=pr_id
    )
    if pr.status != PRStatus.DRAFT:
        raise StateTransitionError("Only draft purchase requests can be edited.")
    if current_user.role == UserRole.EMPLOYEE and pr.requester_id != current_user.id:
        raise ForbiddenError("Employees can edit only their own purchase requests.")

    if payload.title is not None:
        pr.title = payload.title.strip()
    if payload.department is not None:
        pr.department = payload.department.strip()
    if payload.priority is not None:
        pr.priority = payload.priority
    if payload.estimated_budget is not None:
        pr.estimated_budget = payload.estimated_budget
    if payload.expected_delivery_date is not None:
        pr.expected_delivery_date = payload.expected_delivery_date
    if payload.justification is not None:
        pr.justification = payload.justification.strip()
    if payload.supporting_notes is not None:
        pr.supporting_notes = payload.supporting_notes.strip()
    if payload.supporting_docs is not None:
        pr.supporting_docs = [d.model_dump(mode="json") for d in payload.supporting_docs]

    if payload.line_items is not None:
        pr.line_items.clear()
        db.flush()
        for item in payload.line_items:
            pr.line_items.append(
                PRLineItem(
                    organization_id=organization_id,
                    purchase_request_id=pr.id,
                    item_name=item.item_name.strip(),
                    sku_or_spec=item.sku_or_spec.strip(),
                    quantity=item.quantity,
                    unit=item.unit.strip(),
                    target_unit_price=item.target_unit_price,
                )
            )

    db.commit()
    return get_purchase_request_detail(
        db, current_user=current_user, organization_id=organization_id, pr_id=pr.id
    )


def transition_purchase_request(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    pr_id: UUID,
    target_status: PRStatus,
    comment: str = "",
) -> PurchaseRequest:
    pr = get_purchase_request_detail(
        db, current_user=current_user, organization_id=organization_id, pr_id=pr_id
    )
    if target_status not in ALLOWED_TRANSITIONS.get(pr.status, set()):
        raise StateTransitionError(
            f"Cannot transition purchase request from '{pr.status.value}' "
            f"to '{target_status.value}'."
        )

    if target_status == PRStatus.SUBMITTED:
        if current_user.role == UserRole.EMPLOYEE and pr.requester_id != current_user.id:
            raise ForbiddenError("Employees can submit only their own purchase requests.")

    if target_status in {PRStatus.UNDER_REVIEW, PRStatus.APPROVED, PRStatus.REJECTED}:
        pr.reviewer_id = current_user.id
    if target_status == PRStatus.REJECTED:
        pr.rejection_reason = comment.strip() or "Rejected during procurement review."

    prev_status = pr.status
    pr.status = target_status
    db.add(
        PRStatusHistory(
            organization_id=organization_id,
            purchase_request_id=pr.id,
            from_status=prev_status.value,
            to_status=target_status.value,
            changed_by=current_user.id,
            comment=comment.strip() or f"Transitioned to {target_status.value}.",
        )
    )
    db.commit()
    return get_purchase_request_detail(
        db, current_user=current_user, organization_id=organization_id, pr_id=pr.id
    )
