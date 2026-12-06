# MC4.2.3 - Tenant-Isolated Hybrid RAG Retrieval with Mandatory Citations & UI

**Module:** M4-documents-and-rag | **Chunk:** C4.2-knowledge-base-hybrid-rag

## 6-Layer Lifecycle Specification
1. **Repository & Service (`backend/app/repositories/kb_repo.py`, `backend/app/services/rag_service.py`):**
   - Hybrid search strictly filtered by `WHERE organization_id = :org_id`:
     - Vector top-K (`1 - (embedding <=> :query_vec)` cosine similarity)
     - Full-text top-K (`ts_rank_cd(tsv_content, plainto_tsquery('english', :query))`)
     - Combined via **Reciprocal Rank Fusion (RRF)**: `score = 1/(60 + rank_vec) + 1/(60 + rank_fts)`.
   - `answer_policy_query(org_id, query)`: If 0 chunks meet relevance threshold, returns `"No supporting organizational policy found."` with `citations=[]` (zero hallucinated citations). Otherwise generates grounded answer citing exact `[doc_title | section | chunk_id]`.
2. **Routes (`backend/app/api/v1/knowledge_base.py`):** `POST /api/v1/knowledge-base/query` (all org roles).
3. **Client API & UI (`frontend/src/app/knowledge-base/page.tsx`):**
   - Policy Library table (upload modal for admins/managers, doc type badge, chunk count, delete action).
   - Interactive Policy RAG Q&A panel displaying grounded answers and clickable source citation cards showing exact matched policy excerpt and document title.

## Verification Gate
- Tenant isolation test confirms Org B querying Org A's exclusive policy keyword returns 0 chunks and 0 citations; matching Org A query returns exact source citations.
