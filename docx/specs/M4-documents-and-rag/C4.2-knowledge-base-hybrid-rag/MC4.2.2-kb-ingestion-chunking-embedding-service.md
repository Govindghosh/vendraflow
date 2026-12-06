# MC4.2.2 - Knowledge Base Ingestion, Chunking & Embedding Service

**Module:** M4-documents-and-rag | **Chunk:** C4.2-knowledge-base-hybrid-rag

## 6-Layer Lifecycle Specification
1. **Service (`backend/app/services/kb_service.py`):**
   - Extracts text from uploaded policy/contract/guideline (PDF/TXT/MD) via `doc_parser`.
   - Chunks text deterministically (~500-700 chars with ~80-char overlap, preserving markdown/heading `section_title`).
   - Generates 768-dim embeddings in batch via `LLMGateway.embed_texts(...)` (`gemini` or deterministic `mock`).
   - Inserts `knowledge_chunks` with `to_tsvector('english', content)` + `embedding` inside a single DB transaction.
2. **Controller & Routes (`backend/app/api/v1/knowledge_base.py`):**
   - `POST /api/v1/knowledge-base/documents` (`super_admin`, `org_admin`, `procurement_manager`)
   - `GET /api/v1/knowledge-base/documents` (all org roles)
   - `DELETE /api/v1/knowledge-base/documents/{doc_id}` (`super_admin`, `org_admin`, `procurement_manager`)
3. **Client API (`frontend/src/lib/api/knowledge-base.ts`):** `uploadKnowledgeDoc`, `listKnowledgeDocs`, `deleteKnowledgeDoc`.

## Verification Gate
- Uploading a policy Markdown/PDF creates `knowledge_documents` and >0 `knowledge_chunks` with populated `embedding` and `tsv_content`.
