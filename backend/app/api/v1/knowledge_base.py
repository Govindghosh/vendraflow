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
from app.models.knowledge_base import KnowledgeDocType
from app.models.user import User, UserRole
from app.schemas.knowledge_base import KnowledgeDocumentDTO, KnowledgeQueryRequest
from app.services.kb_service import (
    delete_knowledge_document,
    ingest_knowledge_document,
    list_knowledge_documents,
)
from app.services.rag_service import query_knowledge_base_with_citations

router = APIRouter(prefix="/knowledge-base", tags=["Knowledge Base & RAG"])


@router.get("/documents")
def get_kb_documents(
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    docs, total = list_knowledge_documents(
        db, organization_id=tenant_id, allow_cross_tenant=allow_global
    )
    return {
        "data": [KnowledgeDocumentDTO.model_validate(d).model_dump(mode="json") for d in docs],
        "meta": {"request_id": request_id_ctx.get(), "total": total},
    }


@router.post("/documents", status_code=status.HTTP_201_CREATED)
async def post_kb_document(
    title: str = Form(...),
    doc_type: KnowledgeDocType = Form(default=KnowledgeDocType.POLICY),
    file: UploadFile = File(...),
    current_user: User = Depends(
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.PROCUREMENT_MANAGER)
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    content = await file.read()
    doc = await ingest_knowledge_document(
        db,
        organization_id=organization_id,
        uploaded_by=current_user.id,
        title=title,
        doc_type=doc_type,
        file_name=file.filename or "policy.md",
        content_bytes=content,
    )
    return {
        "data": KnowledgeDocumentDTO.model_validate(doc).model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.delete("/documents/{doc_id}")
def remove_kb_document(
    doc_id: UUID,
    _: User = Depends(
        require_roles(UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.PROCUREMENT_MANAGER)
    ),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    delete_knowledge_document(db, organization_id=organization_id, doc_id=doc_id)
    return {
        "data": {"deleted": True, "document_id": str(doc_id)},
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/query")
async def post_kb_query(
    payload: KnowledgeQueryRequest,
    _: User = Depends(get_current_user),
    organization_id: UUID = Depends(get_required_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    result = await query_knowledge_base_with_citations(
        db,
        organization_id=organization_id,
        query=payload.query,
        top_k=payload.top_k,
    )
    return {
        "data": result.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
