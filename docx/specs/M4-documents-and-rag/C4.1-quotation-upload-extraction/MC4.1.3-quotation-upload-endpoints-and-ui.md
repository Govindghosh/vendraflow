# MC4.1.3 - Quotation Upload API Endpoints & PR Quotation Panel UI

**Module:** M4-documents-and-rag | **Chunk:** C4.1-quotation-upload-extraction

## 6-Layer Lifecycle Specification
1. **Service (`backend/app/services/quotation_service.py`):**
   - Parses uploaded file -> runs sanitizer -> invokes Extraction Agent -> runs deterministic calculator (`MC5.1.1`) -> persists `supplier_quotations` & `quotation_line_items`.
2. **Controller & Routes (`backend/app/api/v1/quotations.py`):**
   - `POST /api/v1/purchase-requests/{pr_id}/quotations` (multipart `file` + `supplier_id`, allowed for `procurement_manager`, `employee` on own PR, `org_admin`, `super_admin`).
   - `GET /api/v1/purchase-requests/{pr_id}/quotations`
   - `GET /api/v1/quotations/{quotation_id}`
3. **Client API (`frontend/src/lib/api/quotations.ts`):** `uploadQuotation`, `listPrQuotations`, `getQuotation`.
4. **UI (`frontend/src/components/quotations/QuotationUploadPanel.tsx` embedded in `/purchase-requests/[id]`):**
   - Supplier selector + PDF/TXT/MD file dropzone.
   - Quotation cards showing extracted line items, deterministic subtotal/tax/grand total, delivery lead days, payment terms, missing-field notices, and a red `ShieldAlert` banner whenever `injection_detected=true`.

## Verification Gate
- Uploading a PDF/TXT/MD quotation in UI renders extracted structured fields and deterministic totals; poisoned quote displays security warning banner.
