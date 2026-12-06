# Registry: M4 - AI Document Processing & Knowledge Base RAG

**Last verified:** 2026-12-06 / M4 verified (`pytest` 15/15, `ruff` 0 errors, `next build` pass)

## 1. Database Models (`[VERIFIED]`)
- `PRSupportingAttachment` (`pr_supporting_attachments`), `SupplierQuotation` (`supplier_quotations`), `QuotationLineItem` (`quotation_line_items`), `ExtractionStatus` in [quotation.py](../../backend/app/models/quotation.py).
- `KnowledgeDocument` (`knowledge_documents`), `KnowledgeChunk` (`knowledge_chunks` with `Vector(768)` + `tsvector` GIN in Postgres), `KnowledgeDocType`, `KnowledgeDocStatus` in [knowledge_base.py](../../backend/app/models/knowledge_base.py).
- Migration: [0005_m4_docs_and_rag.py](../../backend/alembic/versions/0005_m4_docs_and_rag.py).

## 2. Backend Services, Repositories & Agents (`[VERIFIED]`)
- [doc_parser.py](../../backend/app/services/doc_parser.py): Safe PDF (`pdfplumber`/`pypdf`), TXT, MD parser + size/extension validation.
- [sanitizer.py](../../backend/app/ai/sanitizer.py): `<untrusted_quotation_document>` delimiter + instruction-override pattern scanner.
- [extraction_agent.py](../../backend/app/ai/agents/extraction_agent.py): Strict `ExtractedQuotationSchema` extraction (zero recommendation/tool fields).
- [pricing_engine.py](../../backend/app/services/pricing_engine.py): Pure `Decimal` financials & 5-criteria weighted scorer.
- [quotation_repo.py](../../backend/app/repositories/quotation_repo.py) & [quotation_service.py](../../backend/app/services/quotation_service.py).
- [kb_repo.py](../../backend/app/repositories/kb_repo.py), [kb_service.py](../../backend/app/services/kb_service.py), [rag_service.py](../../backend/app/services/rag_service.py): Tenant-isolated Hybrid RRF (`pgvector` + `tsvector`) with mandatory citations.

## 3. Controllers & Routes (`[VERIFIED]`)
- [quotations.py](../../backend/app/api/v1/quotations.py): `GET/POST /purchase-requests/{pr_id}/supporting-docs`, `GET/POST /purchase-requests/{pr_id}/quotations`, `GET /quotations/{quotation_id}`.
- [knowledge_base.py](../../backend/app/api/v1/knowledge_base.py): `GET/POST/DELETE /knowledge-base/documents`, `POST /knowledge-base/query`.

## 4. Client API & Frontend UI (`[VERIFIED]`)
- [types/documents.ts](../../frontend/src/types/documents.ts), [lib/api/documents.ts](../../frontend/src/lib/api/documents.ts).
- [QuotationUploadPanel.tsx](../../frontend/src/components/quotations/QuotationUploadPanel.tsx) embedded in `/purchase-requests/[id]`.
- [knowledge-base/page.tsx](../../frontend/src/app/knowledge-base/page.tsx).
