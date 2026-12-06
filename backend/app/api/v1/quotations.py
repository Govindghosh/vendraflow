from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_tenant,
    get_current_user,
    get_required_tenant,
    require_roles,
)
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.quotation import PRSupportingAttachmentDTO, SupplierQuotationDTO
from app.services.quotation_service import (
    attach_pr_supporting_document,
    get_quotation_detail,
    list_pr_quotations,
    list_pr_supporting_documents,
    upload_and_extract_quotation,
)

router = APIRouter(tags=["Quotations & PR Documents"])


@router.get("/purchase-requests/{pr_id}/supporting-docs")
def get_pr_supporting_docs(
    pr_id: UUID,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    docs = list_pr_supporting_documents(
        db,
        current_user=current_user,
        organization_id=tenant_id,
        pr_id=pr_id,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": [PRSupportingAttachmentDTO.model_validate(d).model_dump(mode="json") for d in docs],
        "meta": {"request_id": request_id_ctx.get(), "total": len(docs)},
    }


@router.post(
    "/purchase-requests/{pr_id}/supporting-docs",
    status_code=status.HTTP_201_CREATED,
)
async def post_pr_supporting_doc(
    pr_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.PROCUREMENT_MANAGER,
            UserRole.EMPLOYEE,
        )
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    content = await file.read()
    attachment = attach_pr_supporting_document(
        db,
        current_user=current_user,
        organization_id=organization_id,
        pr_id=pr_id,
        file_name=file.filename or "attachment.txt",
        content_bytes=content,
    )
    return {
        "data": PRSupportingAttachmentDTO.model_validate(attachment).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.get("/purchase-requests/{pr_id}/quotations")
def get_quotations_for_pr(
    pr_id: UUID,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    items = list_pr_quotations(
        db,
        current_user=current_user,
        organization_id=tenant_id,
        pr_id=pr_id,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": [SupplierQuotationDTO.model_validate(q).model_dump(mode="json") for q in items],
        "meta": {"request_id": request_id_ctx.get(), "total": len(items)},
    }


@router.post(
    "/purchase-requests/{pr_id}/quotations",
    status_code=status.HTTP_201_CREATED,
)
async def post_quotation_upload(
    pr_id: UUID,
    supplier_id: UUID = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.PROCUREMENT_MANAGER,
            UserRole.EMPLOYEE,
        )
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    content = await file.read()
    quotation = await upload_and_extract_quotation(
        db,
        current_user=current_user,
        organization_id=organization_id,
        pr_id=pr_id,
        supplier_id=supplier_id,
        file_name=file.filename or "quotation.txt",
        content_bytes=content,
    )
    return {
        "data": SupplierQuotationDTO.model_validate(quotation).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.get("/quotations/{quotation_id}")
def get_quotation(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    quotation = get_quotation_detail(
        db,
        organization_id=tenant_id,
        quotation_id=quotation_id,
        allow_cross_tenant=allow_global,
    )
    return {
        "data": SupplierQuotationDTO.model_validate(quotation).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
