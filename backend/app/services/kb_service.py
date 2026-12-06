import re
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.gateway import LLMGateway
from app.core.exceptions import NotFoundError
from app.models.knowledge_base import (
    KnowledgeChunk,
    KnowledgeDocStatus,
    KnowledgeDocType,
    KnowledgeDocument,
)
from app.repositories.kb_repo import KnowledgeRepository
from app.services.doc_parser import parse_document_bytes


@dataclass(frozen=True)
class ChunkDraft:
    chunk_index: int
    section_title: str
    page_number: int
    content: str


def chunk_document_pages(
    pages: list[tuple[int, str]], *, max_chars: int = 600, overlap: int = 80
) -> list[ChunkDraft]:
    """Deterministically chunk pages with heading/section and page metadata."""
    drafts: list[ChunkDraft] = []
    idx = 0
    current_section = "General"

    for page_num, page_text in pages:
        lines = page_text.splitlines()
        buffer = ""
        for raw_line in lines:
            line = raw_line.strip()
            if not line:
                continue
            heading_match = re.match(r"^(?:#{1,3}\s+|Section\s+\d+[:.\-\s]+)(.+)$", line, re.I)
            if heading_match:
                if buffer.strip():
                    drafts.append(
                        ChunkDraft(idx, current_section, page_num, buffer.strip())
                    )
                    idx += 1
                    buffer = ""
                current_section = heading_match.group(1).strip()[:200]
                continue

            if len(buffer) + len(line) + 1 > max_chars and buffer.strip():
                drafts.append(ChunkDraft(idx, current_section, page_num, buffer.strip()))
                idx += 1
                tail = buffer.strip()[-overlap:] if overlap > 0 else ""
                buffer = f"{tail} {line}".strip()
            else:
                buffer = f"{buffer}\n{line}".strip() if buffer else line

        if buffer.strip():
            drafts.append(ChunkDraft(idx, current_section, page_num, buffer.strip()))
            idx += 1

    return drafts


async def ingest_knowledge_document(
    db: Session,
    *,
    organization_id: UUID,
    uploaded_by: UUID,
    title: str,
    doc_type: KnowledgeDocType,
    file_name: str,
    content_bytes: bytes,
) -> KnowledgeDocument:
    parsed = parse_document_bytes(file_name, content_bytes)
    chunks = chunk_document_pages(parsed.pages)
    gateway = LLMGateway()
    embeddings = await gateway.embed_texts([c.content for c in chunks])

    doc = KnowledgeDocument(
        organization_id=organization_id,
        title=title.strip(),
        doc_type=doc_type,
        file_name=parsed.file_name,
        file_type=parsed.file_type,
        uploaded_by=uploaded_by,
        chunk_count=len(chunks),
        status=KnowledgeDocStatus.READY,
    )
    db.add(doc)
    db.flush()

    for draft, vector in zip(chunks, embeddings, strict=True):
        db.add(
            KnowledgeChunk(
                organization_id=organization_id,
                document_id=doc.id,
                chunk_index=draft.chunk_index,
                section_title=draft.section_title,
                page_number=draft.page_number,
                content=draft.content,
                embedding=vector,
                metadata_json={
                    "document_title": doc.title,
                    "doc_type": doc_type.value,
                    "section": draft.section_title,
                    "page": draft.page_number,
                },
            )
        )

    db.commit()
    db.refresh(doc)
    return doc


def list_knowledge_documents(
    db: Session,
    *,
    organization_id: UUID | None,
    allow_cross_tenant: bool = False,
) -> tuple[list[KnowledgeDocument], int]:
    repo = KnowledgeRepository(db)
    return repo.list_paginated(
        organization_id, page=1, page_size=100, allow_cross_tenant=allow_cross_tenant
    )


def delete_knowledge_document(
    db: Session, *, organization_id: UUID, doc_id: UUID
) -> None:
    repo = KnowledgeRepository(db)
    doc = repo.get_by_id(organization_id, doc_id)
    if doc is None:
        raise NotFoundError("Knowledge base document not found.")
    db.delete(doc)
    db.commit()
