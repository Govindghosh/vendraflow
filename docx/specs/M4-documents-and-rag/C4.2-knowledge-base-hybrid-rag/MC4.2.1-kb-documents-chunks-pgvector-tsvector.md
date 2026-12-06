# MC4.2.1 - Knowledge Base Documents & Chunks Models (pgvector + tsvector)

**Module:** M4-documents-and-rag | **Chunk:** C4.2-knowledge-base-hybrid-rag

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/knowledge_base.py` + Alembic migration):**
   - `knowledge_documents` (`TenantScopedMixin`): `title`, `doc_type` (`policy|contract|guideline`), `file_name`, `file_type`, `uploaded_by`, `chunk_count`, `status` (`ready|processing|failed`), `created_at`.
   - `knowledge_chunks` (`TenantScopedMixin`): `document_id` (FK -> `knowledge_documents.id` ondelete CASCADE), `chunk_index` (int), `section_title` (str), `content` (text), `tsv_content` (`TSVECTOR` computed/indexed via GIN), `embedding` (`Vector(768)` indexed via IVFFlat/HNSW cosine ops), `metadata_json` (JSONB).
   - Composite index `(organization_id, document_id)` + GIN index on `tsv_content` + vector index on `embedding`.

## Verification Gate
- Alembic migration creates `knowledge_documents` and `knowledge_chunks` with `vector(768)` and `tsvector` GIN index cleanly.
