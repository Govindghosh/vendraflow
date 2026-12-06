from decimal import Decimal
from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.agents.extraction_agent import run_document_extraction_agent
from app.core.exceptions import NotFoundError
from app.models.quotation import (
    ExtractionStatus,
    PRSupportingAttachment,
    QuotationLineItem,
    SupplierQuotation,
)
from app.models.user import User, UserRole
from app.repositories.pr_repo import PurchaseRequestRepository
from app.repositories.quotation_repo import PRAttachmentRepository, QuotationRepository
from app.repositories.supplier_repo import SupplierRepository
from app.services.doc_parser import parse_document_bytes
from app.services.pricing_engine import compute_quotation_financials


def attach_pr_supporting_document(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    pr_id: UUID,
    file_name: str,
    content_bytes: bytes,
) -> PRSupportingAttachment:
    pr_repo = PurchaseRequestRepository(db)
    requester_filter = current_user.id if current_user.role == UserRole.EMPLOYEE else None
    pr = pr_repo.get_detail_by_id(organization_id, pr_id, requester_id=requester_filter)
    if pr is None:
        raise NotFoundError("Purchase request not found.")

    parsed = parse_document_bytes(file_name, content_bytes)
    attachment = PRSupportingAttachment(
        organization_id=organization_id,
        purchase_request_id=pr.id,
        uploaded_by=current_user.id,
        file_name=parsed.file_name,
        file_type=parsed.file_type,
        file_hash_sha256=parsed.file_hash_sha256,
        extracted_summary=parsed.full_text[:400],
        char_count=len(parsed.full_text),
    )
    db.add(attachment)

    docs = list(pr.supporting_docs or [])
    docs.append(
        {
            "name": parsed.file_name,
            "reference_note": f"{parsed.file_type.upper()} ({len(parsed.full_text)} chars)",
        }
    )
    pr.supporting_docs = docs
    db.commit()
    db.refresh(attachment)
    return attachment


def list_pr_supporting_documents(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID | None,
    pr_id: UUID,
    allow_cross_tenant: bool = False,
) -> list[PRSupportingAttachment]:
    pr_repo = PurchaseRequestRepository(db)
    requester_filter = current_user.id if current_user.role == UserRole.EMPLOYEE else None
    pr = pr_repo.get_detail_by_id(
        organization_id,
        pr_id,
        requester_id=requester_filter,
        allow_cross_tenant=allow_cross_tenant,
    )
    if pr is None:
        raise NotFoundError("Purchase request not found.")
    return PRAttachmentRepository(db).list_by_pr(
        organization_id, pr_id, allow_cross_tenant=allow_cross_tenant
    )


async def upload_and_extract_quotation(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID,
    pr_id: UUID,
    supplier_id: UUID,
    file_name: str,
    content_bytes: bytes,
) -> SupplierQuotation:
    pr_repo = PurchaseRequestRepository(db)
    requester_filter = current_user.id if current_user.role == UserRole.EMPLOYEE else None
    pr = pr_repo.get_detail_by_id(organization_id, pr_id, requester_id=requester_filter)
    if pr is None:
        raise NotFoundError("Purchase request not found.")

    supplier = SupplierRepository(db).get_by_id(organization_id, supplier_id)
    if supplier is None:
        raise NotFoundError("Authorized supplier not found in this organization.")

    parsed = parse_document_bytes(file_name, content_bytes)

    extracted, injection_detected, security_warnings = await run_document_extraction_agent(
        db=db,
        organization_id=organization_id,
        raw_text=parsed.full_text,
    )
    totals = compute_quotation_financials(
        extracted,
        pr_estimated_budget=Decimal(str(pr.estimated_budget)),
    )

    quotation = SupplierQuotation(
        organization_id=organization_id,
        purchase_request_id=pr.id,
        supplier_id=supplier.id,
        uploaded_by=current_user.id,
        file_name=parsed.file_name,
        file_type=parsed.file_type,
        file_hash_sha256=parsed.file_hash_sha256,
        raw_text_length=len(parsed.full_text),
        extraction_status=ExtractionStatus.EXTRACTED,
        extracted_payload=extracted.model_dump(mode="json"),
        deterministic_totals=totals,
        prompt_injection_detected=injection_detected,
        security_warnings=security_warnings,
        missing_fields=list(extracted.missing_fields),
    )
    db.add(quotation)
    db.flush()

    for line in totals["line_breakdowns"]:
        db.add(
            QuotationLineItem(
                organization_id=organization_id,
                quotation_id=quotation.id,
                product_name=line["product_name"],
                quantity=Decimal(line["quantity"]),
                unit_price=Decimal(line["unit_price"]),
                tax_rate_percent=Decimal(line["tax_rate_percent"]),
                line_total=Decimal(line["line_total"]),
                tax_amount=Decimal(line["tax_amount"]),
                availability_status=line["availability_status"],
            )
        )

    db.commit()
    return QuotationRepository(db).get_with_lines(organization_id, quotation.id)  # type: ignore[return-value]


def list_pr_quotations(
    db: Session,
    *,
    current_user: User,
    organization_id: UUID | None,
    pr_id: UUID,
    allow_cross_tenant: bool = False,
) -> list[SupplierQuotation]:
    pr_repo = PurchaseRequestRepository(db)
    requester_filter = current_user.id if current_user.role == UserRole.EMPLOYEE else None
    pr = pr_repo.get_detail_by_id(
        organization_id,
        pr_id,
        requester_id=requester_filter,
        allow_cross_tenant=allow_cross_tenant,
    )
    if pr is None:
        raise NotFoundError("Purchase request not found.")
    return QuotationRepository(db).list_by_pr(
        organization_id, pr_id, allow_cross_tenant=allow_cross_tenant
    )


def get_quotation_detail(
    db: Session,
    *,
    organization_id: UUID | None,
    quotation_id: UUID,
    allow_cross_tenant: bool = False,
) -> SupplierQuotation:
    q = QuotationRepository(db).get_with_lines(
        organization_id, quotation_id, allow_cross_tenant=allow_cross_tenant
    )
    if q is None:
        raise NotFoundError("Quotation not found.")
    return q
