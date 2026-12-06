# MC4.1.1 - Quotation Models & Safe PDF/TXT/Markdown Document Parser

**Module:** M4-documents-and-rag | **Chunk:** C4.1-quotation-upload-extraction

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/quotation.py` + Alembic migration):**
   - `supplier_quotations` (`TenantScopedMixin`): `purchase_request_id` (FK), `supplier_id` (FK), `uploaded_by` (FK), `file_name`, `file_type` (`pdf|txt|md`), `file_hash_sha256`, `extraction_status` (`pending|extracted|failed|corrected`), `extracted_payload` (JSONB), `deterministic_totals` (JSONB), `injection_detected` (bool), `security_flags` (JSONB), `missing_fields` (JSONB), `created_at`, `updated_at`.
   - `quotation_line_items` (`TenantScopedMixin`): `quotation_id` (FK), `product_name`, `quantity` (Numeric), `unit_price` (Numeric), `tax_rate_percent` (Numeric), `line_total` (Numeric), `tax_amount` (Numeric), `availability_status` (str).
2. **Parser Service (`backend/app/services/doc_parser.py`):**
   - Validates extension (`.pdf`, `.txt`, `.md`) and size (`<= MAX_UPLOAD_SIZE_MB`).
   - Extracts text using `pdfplumber` (fallback `pypdf`) for PDF, UTF-8 decode for TXT/MD.
   - Rejects empty/unreadable files with `VALIDATION_ERROR`.

## Verification Gate
- Unit tests extract text cleanly from sample PDF, TXT, and MD files and reject disallowed file types (e.g., `.exe`).
