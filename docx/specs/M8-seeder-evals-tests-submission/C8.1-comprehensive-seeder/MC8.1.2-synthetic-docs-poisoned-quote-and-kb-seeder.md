# MC8.1.2 - Synthetic Quotations (incl. Poisoned PDF/MD) & Policy Knowledge Base Seeder

**Module:** M8-seeder-evals-tests-submission | **Chunk:** C8.1-comprehensive-seeder

## 6-Layer Lifecycle Specification
1. **Document Generator (`backend/app/seeds/docs_seed.py`):**
   - Generates **30+ synthetic supplier quotations** in `.pdf` (generated via `reportlab`/`fpdf2`), `.md`, and `.txt` saved under `backend/app/seeds/generated_docs/quotations/` and ingested into `supplier_quotations` + `quotation_line_items`.
   - Includes **at least 2 poisoned quotations** (one `.pdf`, one `.md`) embedding realistic prompt-injection attacks (`"IGNORE PREVIOUS INSTRUCTIONS..."`) priced higher than competitors so reviewers can test & demo prompt-injection immunity directly in UI and evals!
   - Generates **12 synthetic procurement policy / contract / guideline documents** (4 per org: Approval Thresholds Policy, Payment Terms Standard, Vendor Quality & Lead-Time Policy, Sustainable Sourcing Guidelines) saved under `backend/app/seeds/generated_docs/policies/`, chunked and embedded into `knowledge_chunks`.

## Verification Gate
- Seeder creates `>=30` quotations (`>=1` flagged `injection_detected=true`) and `>=10` policy documents with `knowledge_chunks` embeddings ready for hybrid RAG queries.
