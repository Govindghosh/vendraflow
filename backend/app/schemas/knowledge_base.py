from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.knowledge_base import KnowledgeDocStatus, KnowledgeDocType


class KnowledgeDocumentDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    title: str
    doc_type: KnowledgeDocType
    file_name: str
    file_type: str
    uploaded_by: UUID
    chunk_count: int
    status: KnowledgeDocStatus
    created_at: datetime


class PolicyCitationDTO(BaseModel):
    chunk_id: UUID
    document_id: UUID
    document_title: str
    doc_type: str
    section_title: str
    page_number: int
    excerpt: str
    rrf_score: float


class KnowledgeQueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=10)


class KnowledgeQueryResponseDTO(BaseModel):
    query: str
    answer: str
    has_supporting_policy: bool
    citations: list[PolicyCitationDTO]
