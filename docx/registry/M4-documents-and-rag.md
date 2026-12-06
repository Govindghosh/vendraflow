# Registry: M4 - AI Document Processing & Knowledge Base RAG

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Database Models (`[PLANNED]`)
- `supplier_quotations` (`backend/app/models/quotation.py`): `id`, `organization_id`, `purchase_request_id`, `supplier_id`, `file_name`, `file_type` (`pdf|txt|md`), `file_hash`, `raw_text_redacted_preview`, `extraction_status`, `extracted_payload` (JSONB validated against `ExtractedQuotationSchema`), `injection_detected`, `security_flags` (JSONB), `deterministic_totals` (JSONB), `created_at`.
- `quotation_line_items` (`backend/app/models/quotation.py`): `id`, `organization_id`, `quotation_id`, `product_name`, `quantity`, `unit_price`, `tax_rate_percent`, `line_total`, `tax_amount`, `availability_status`.
- `knowledge_documents` (`backend/app/models/knowledge_base.py`): `id`, `organization_id`, `title`, `doc_type` (`policy|contract|guideline`), `file_name`, `file_type`, `uploaded_by`, `chunk_count`, `status`, `created_at`.
- `knowledge_chunks` (`backend/app/models/knowledge_base.py`): `id`, `organization_id`, `document_id`, `chunk_index`, `section_title`, `content`, `tsv_content` (`TSVECTOR` generated/trigger), `embedding` (`VECTOR(768)`), `metadata_json`, `created_at`.

## 2. Backend Services (`[PLANNED]`)
- `backend/app/services/doc_parser.py`: PDF (`pdfplumber`/`pypdf`), TXT, MD text extractor + upload size/MIME guard.
- `backend/app/ai/sanitizer.py`: `<untrusted_quotation_document>` wrapper + injection pattern scanner.
- `backend/app/services/quotation_service.py`: Upload, extraction trigger, deterministic total enrichment.
- `backend/app/services/rag_service.py`: Document chunking, embedding generation, hybrid search (pgvector cosine + Postgres `tsvector` via Reciprocal Rank Fusion) strictly filtered by `organization_id`, citation formatter.

## 3. Controllers & Routes (`[PLANNED]`)
- `POST /api/v1/purchase-requests/{pr_id}/quotations` (multipart upload or text)
- `GET /api/v1/purchase-requests/{pr_id}/quotations`, `GET /api/v1/quotations/{id}`
- `POST /api/v1/knowledge-base/documents`, `GET /api/v1/knowledge-base/documents`, `DELETE /api/v1/knowledge-base/documents/{id}`
- `POST /api/v1/knowledge-base/query` (returns answer + mandatory chunk citations)

## 4. Client API & Frontend UI (`[PLANNED]`)
- `frontend/src/lib/api/quotations.ts`, `frontend/src/lib/api/knowledge-base.ts`
- Pages/Panels: Quotation upload & extracted schema inspector in `/purchase-requests/[id]`; `/knowledge-base` page with policy upload & cited RAG Q&A.
