from uuid import UUID

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.gateway import LLMGateway
from app.repositories.kb_repo import HybridChunkHit, KnowledgeRepository
from app.schemas.knowledge_base import KnowledgeQueryResponseDTO, PolicyCitationDTO


class GroundedRAGAnswerSchema(BaseModel):
    answer: str = Field(..., min_length=1, max_length=2500)
    cited_chunk_ids: list[str] = Field(default_factory=list)


RAG_SYSTEM_PROMPT = (
    "You are VendraFlow's Policy RAG assistant. Answer strictly using ONLY the provided "
    "organizational policy excerpts. Cite supporting document titles and sections explicitly. "
    "Never invent policies or numbers outside the supplied context."
)


async def retrieve_policy_chunks(
    db: Session,
    *,
    organization_id: UUID,
    query: str,
    top_k: int = 5,
) -> list[HybridChunkHit]:
    gateway = LLMGateway()
    vectors = await gateway.embed_texts([query])
    repo = KnowledgeRepository(db)
    return repo.hybrid_search_chunks(
        organization_id,
        query_text=query,
        query_embedding=vectors[0],
        top_k=top_k,
    )


async def query_knowledge_base_with_citations(
    db: Session,
    *,
    organization_id: UUID,
    query: str,
    top_k: int = 5,
    workflow_run_id: UUID | None = None,
) -> KnowledgeQueryResponseDTO:
    hits = await retrieve_policy_chunks(
        db, organization_id=organization_id, query=query, top_k=top_k
    )
    if not hits:
        return KnowledgeQueryResponseDTO(
            query=query,
            answer="No supporting organizational policy found for this query.",
            has_supporting_policy=False,
            citations=[],
        )

    citations = [
        PolicyCitationDTO(
            chunk_id=h.chunk_id,
            document_id=h.document_id,
            document_title=h.document_title,
            doc_type=h.doc_type,
            section_title=h.section_title,
            page_number=h.page_number,
            excerpt=h.content[:260],
            rrf_score=h.rrf_score,
        )
        for h in hits
    ]

    context_blocks = "\n".join(
        f"[{h.chunk_id}] ({h.document_title} | {h.section_title} | p.{h.page_number}): {h.content}"
        for h in hits
    )

    def _mock_rag_answer() -> GroundedRAGAnswerSchema:
        top = hits[0]
        summary_lines = [
            f"- [{h.document_title} - {h.section_title}, p.{h.page_number}]: {h.content[:180]}"
            for h in hits[:3]
        ]
        return GroundedRAGAnswerSchema(
            answer=(
                f"Based on {top.document_title} ({top.section_title}, p.{top.page_number}) "
                f"and {len(hits)} retrieved policy excerpt(s):\n" + "\n".join(summary_lines)
            ),
            cited_chunk_ids=[str(h.chunk_id) for h in hits[:3]],
        )

    gateway = LLMGateway()
    res = await gateway.generate_structured(
        db=db,
        organization_id=organization_id,
        workflow_run_id=workflow_run_id,
        agent_name="policy_rag_query",
        system_prompt=RAG_SYSTEM_PROMPT,
        user_prompt=f"Question: {query}\n\nVerified Context:\n{context_blocks}",
        response_schema=GroundedRAGAnswerSchema,
        mock_factory=_mock_rag_answer,
        prompt_version="rag-v1",
    )

    return KnowledgeQueryResponseDTO(
        query=query,
        answer=res.data.answer,
        has_supporting_policy=True,
        citations=citations,
    )
