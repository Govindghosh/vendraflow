import math
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.knowledge_base import KnowledgeChunk, KnowledgeDocument
from app.repositories.base import TenantRepository


@dataclass
class HybridChunkHit:
    chunk_id: UUID
    document_id: UUID
    document_title: str
    doc_type: str
    section_title: str
    page_number: int
    content: str
    rrf_score: float


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


class KnowledgeRepository(TenantRepository[KnowledgeDocument]):
    """Tenant-enforced repository for KnowledgeDocuments and hybrid pgvector+tsvector search."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, KnowledgeDocument)

    def hybrid_search_chunks(
        self,
        organization_id: UUID,
        *,
        query_text: str,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[HybridChunkHit]:
        """Execute strictly tenant-isolated hybrid retrieval via Reciprocal Rank Fusion."""
        self._require_org_id(organization_id, allow_cross_tenant=False)
        dialect = self.db.bind.dialect.name if self.db.bind is not None else "sqlite"

        if dialect == "postgresql":
            return self._pg_hybrid_rrf(
                organization_id,
                query_text=query_text,
                query_embedding=query_embedding,
                top_k=top_k,
            )
        return self._python_hybrid_rrf(
            organization_id,
            query_text=query_text,
            query_embedding=query_embedding,
            top_k=top_k,
        )

    def _pg_hybrid_rrf(
        self,
        organization_id: UUID,
        *,
        query_text: str,
        query_embedding: list[float],
        top_k: int,
    ) -> list[HybridChunkHit]:
        vec_literal = "[" + ",".join(str(x) for x in query_embedding) + "]"
        sql = text(
            """
            WITH vec_hits AS (
                SELECT
                    kc.id AS chunk_id,
                    ROW_NUMBER() OVER (ORDER BY kc.embedding <=> CAST(:qvec AS vector)) AS vec_rank
                FROM knowledge_chunks kc
                WHERE kc.organization_id = :org_id
                ORDER BY kc.embedding <=> CAST(:qvec AS vector)
                LIMIT 20
            ),
            fts_hits AS (
                SELECT
                    kc.id AS chunk_id,
                    ROW_NUMBER() OVER (
                        ORDER BY ts_rank_cd(kc.tsv_content, plainto_tsquery('english', :qtext)) DESC
                    ) AS fts_rank
                FROM knowledge_chunks kc
                WHERE kc.organization_id = :org_id
                  AND kc.tsv_content @@ plainto_tsquery('english', :qtext)
                LIMIT 20
            ),
            combined AS (
                SELECT
                    COALESCE(v.chunk_id, f.chunk_id) AS chunk_id,
                    (COALESCE(1.0 / (60.0 + v.vec_rank), 0.0) +
                     COALESCE(1.0 / (60.0 + f.fts_rank), 0.0)) AS rrf_score
                FROM vec_hits v
                FULL OUTER JOIN fts_hits f ON v.chunk_id = f.chunk_id
            )
            SELECT
                kc.id AS chunk_id,
                kc.document_id,
                kd.title AS document_title,
                kd.doc_type,
                kc.section_title,
                kc.page_number,
                kc.content,
                c.rrf_score
            FROM combined c
            JOIN knowledge_chunks kc ON kc.id = c.chunk_id
            JOIN knowledge_documents kd ON kd.id = kc.document_id
            WHERE kc.organization_id = :org_id
            ORDER BY c.rrf_score DESC
            LIMIT :top_k
            """
        )
        rows = self.db.execute(
            sql,
            {
                "org_id": str(organization_id),
                "qvec": vec_literal,
                "qtext": query_text,
                "top_k": top_k,
            },
        ).mappings()
        return [
            HybridChunkHit(
                chunk_id=r["chunk_id"],
                document_id=r["document_id"],
                document_title=r["document_title"],
                doc_type=str(r["doc_type"]),
                section_title=r["section_title"],
                page_number=int(r["page_number"]),
                content=r["content"],
                rrf_score=float(r["rrf_score"]),
            )
            for r in rows
        ]

    def _python_hybrid_rrf(
        self,
        organization_id: UUID,
        *,
        query_text: str,
        query_embedding: list[float],
        top_k: int,
    ) -> list[HybridChunkHit]:
        from sqlalchemy import select

        stmt = (
            select(KnowledgeChunk, KnowledgeDocument)
            .join(KnowledgeDocument, KnowledgeChunk.document_id == KnowledgeDocument.id)
            .where(KnowledgeChunk.organization_id == organization_id)
        )
        pairs = list(self.db.execute(stmt).all())
        if not pairs:
            return []

        q_terms = {
            tok.strip(".,!?;:\"'()").lower()
            for tok in query_text.split()
            if len(tok.strip(".,!?;:\"'()")) >= 2
        }

        vec_scored: list[tuple[UUID, float]] = []
        fts_scored: list[tuple[UUID, float]] = []
        lookup: dict[UUID, tuple[KnowledgeChunk, KnowledgeDocument]] = {}

        for chunk, doc in pairs:
            lookup[chunk.id] = (chunk, doc)
            sim = _cosine_similarity(list(chunk.embedding), query_embedding)
            vec_scored.append((chunk.id, sim))

            haystack = f"{chunk.section_title} {chunk.content}".lower()
            overlap = sum(1 for term in q_terms if term in haystack)
            if overlap > 0:
                fts_scored.append((chunk.id, float(overlap)))

        vec_scored.sort(key=lambda x: x[1], reverse=True)
        fts_scored.sort(key=lambda x: x[1], reverse=True)

        vec_ranks = {cid: idx + 1 for idx, (cid, sim) in enumerate(vec_scored[:20]) if sim > 0.04}
        fts_ranks = {cid: idx + 1 for idx, (cid, _) in enumerate(fts_scored[:20])}

        all_ids = set(vec_ranks.keys()) | set(fts_ranks.keys())
        hits: list[HybridChunkHit] = []
        for cid in all_ids:
            score = (1.0 / (60.0 + vec_ranks[cid]) if cid in vec_ranks else 0.0) + (
                1.0 / (60.0 + fts_ranks[cid]) if cid in fts_ranks else 0.0
            )
            chunk, doc = lookup[cid]
            hits.append(
                HybridChunkHit(
                    chunk_id=chunk.id,
                    document_id=doc.id,
                    document_title=doc.title,
                    doc_type=doc.doc_type.value,
                    section_title=chunk.section_title,
                    page_number=chunk.page_number,
                    content=chunk.content,
                    rrf_score=round(score, 6),
                )
            )

        hits.sort(key=lambda h: h.rrf_score, reverse=True)
        return hits[:top_k]
