from enum import StrEnum
from typing import Any
from uuid import UUID

from pgvector.sqlalchemy import Vector
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.db.base import Base, TenantScopedMixin, TimestampMixin, UUIDMixin

JSONType = JSON().with_variant(JSONB(), "postgresql")
VectorType = JSON().with_variant(Vector(768), "postgresql")


class KnowledgeDocType(StrEnum):
    POLICY = "policy"
    CONTRACT = "contract"
    GUIDELINE = "guideline"


class KnowledgeDocStatus(StrEnum):
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class KnowledgeDocument(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Tenant-isolated organizational procurement policy, contract, or guideline."""

    __tablename__ = "knowledge_documents"

    title: Mapped[str] = mapped_column(String(220), nullable=False)
    doc_type: Mapped[KnowledgeDocType] = mapped_column(
        SAEnum(KnowledgeDocType, name="kb_doc_type_enum", native_enum=False),
        default=KnowledgeDocType.POLICY,
        nullable=False,
        index=True,
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(16), nullable=False)
    uploaded_by: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    chunk_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[KnowledgeDocStatus] = mapped_column(
        SAEnum(KnowledgeDocStatus, name="kb_doc_status_enum", native_enum=False),
        default=KnowledgeDocStatus.READY,
        nullable=False,
    )

    chunks: Mapped[list["KnowledgeChunk"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        order_by="KnowledgeChunk.chunk_index",
    )


class KnowledgeChunk(Base, UUIDMixin, TimestampMixin, TenantScopedMixin):
    """Indexed document chunk storing 768-dim embedding and metadata for hybrid RAG."""

    __tablename__ = "knowledge_chunks"

    document_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("knowledge_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    section_title: Mapped[str] = mapped_column(String(220), default="General", nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(VectorType, nullable=False)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(
        JSONType, default=dict, nullable=False
    )

    document: Mapped[KnowledgeDocument] = relationship(back_populates="chunks")
