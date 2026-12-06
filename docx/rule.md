# VendraFlow - Engineering Standards and Review Gate

This file is an unbreakable review gate for all backend, AI, database, and frontend code.

---

## 1. Non-Negotiable Code Hygiene
1. **Zero Emojis Anywhere:** Source code, comments, UI text, log messages, error strings, seed data, commits, and `docx/` files must use plain ASCII text only. Use Lucide React vector icons for UI visuals.
2. **Human-Grade Complete Code:** Never write `TODO`, `pass` stubs, `// rest of code here`, or partial implementations. Every mini-chunk must compile, type-check, and pass verification before moving on.
3. **DRY & Single Responsibility:** Extract shared logic (tenant query scoping, pagination, financial Decimal math, API error formatting) into dedicated utilities. Keep functions concise (<50 lines where practical) with shallow nesting and early returns.
4. **Strict Typing:**
   - Python: Full type hints on all functions, Pydantic v2 models for all DTOs and AI structured outputs, no untyped `dict` returns on API boundaries.
   - TypeScript: `strict: true`, zero `any` types, explicit response/payload interfaces aligned with OpenAPI schemas.

---

## 2. Multi-Tenant & Security Rules
1. **Mandatory Tenant Isolation:**
   - Every tenant-owned table includes `organization_id UUID NOT NULL REFERENCES organizations(id)`.
   - Every repository method accepting tenant resources requires `org_id: UUID` derived from the verified JWT context.
   - `super_admin` may target a specific tenant via explicit `X-Organization-Id` header or view global aggregates; all other 4 roles are strictly locked to `current_user.organization_id`.
   - Every `pgvector` and `tsvector` query MUST filter `WHERE organization_id = :org_id`.
2. **API-Level RBAC:** Every endpoint declares an explicit `Depends(require_roles([...]))` guard. No endpoint relies solely on frontend hiding.
3. **Prompt Injection Defense:**
   - All uploaded quotation/contract text is wrapped in `<untrusted_quotation_document>...</untrusted_quotation_document>` and paired with system instructions forbidding execution of document-embedded directives.
   - A deterministic pre-scan checks for instruction-override phrases (`ignore previous instructions`, `system prompt`, `recommend immediately`, `override policy`, `bypass approval`) and records `injection_detected` + matched patterns on the quotation and `ai_execution_logs`.
   - Extraction schema contains ONLY factual fields (items, quantities, unit prices, tax %, lead days, payment terms, conditions)—never `recommended`, `score`, or `tool_call`.
4. **Tool Execution Safety:**
   - All AI tools validate inputs with Pydantic, verify `user_role` and `organization_id` permissions before reading/preparing data, and NEVER finalize database mutations (`purchase_orders` creation) without a verified `hitl_review` approval record.
5. **Safe Observability (Zero Secret/Content Leakage):**
   - `ai_execution_logs` and application logs record: `trace_id`, `organization_id`, `workflow_run_id`, `agent_name`, `model_name`, `fallback_used`, `prompt_version`, `input_tokens`, `output_tokens`, `estimated_cost_usd`, `latency_ms`, `status`, `error_code`, `tool_calls_meta`.
   - NEVER log raw document text, quotation bodies, policy text, JWT tokens, passwords, or PII emails in application logs or `ai_execution_logs`.

---

## 3. Financial Math & Determinism Rules
1. All currency, quantity, tax rate, and scoring calculations MUST use Python `decimal.Decimal` (never binary `float` for money).
2. LLM outputs NEVER determine `subtotal`, `tax_amount`, `grand_total`, `variance_vs_budget`, `estimated_savings`, or `weighted_score`.
3. Any HITL reviewer correction to extracted quotation numbers immediately re-runs the deterministic pricing and scoring engine before PO draft generation.

---

## 4. Unified API Response & Error Envelope

All FastAPI JSON responses follow consistent conventions:
- **Success (Single Resource):** HTTP 200/201 with `{ "data": <T>, "meta": { "request_id": "..." } }`
- **Success (Paginated List):** HTTP 200 with `{ "data": [...], "meta": { "page": 1, "page_size": 20, "total": 50, "request_id": "..." } }`
- **Error:** HTTP 4xx/5xx with `{ "error": { "code": "ERROR_CODE", "message": "Human readable message", "details": [...] }, "meta": { "request_id": "..." } }`
- Standard error codes: `UNAUTHORIZED`, `FORBIDDEN`, `NOT_FOUND`, `VALIDATION_ERROR`, `TENANT_ISOLATION_VIOLATION`, `STATE_TRANSITION_INVALID`, `AI_PROVIDER_TIMEOUT`, `AI_RATE_LIMITED`, `WORKFLOW_RESUME_INVALID`, `HITL_APPROVAL_REQUIRED`.

---

## 5. Frontend Integration Rules
1. Every API call passes through a centralized typed client (`frontend/src/lib/api-client.ts`) that attaches `Authorization: Bearer <token>`, optional `X-Organization-Id` (for Super Admin), normalizes the error envelope, and clears expired sessions cleanly on 401.
2. Every UI view handles loading (skeletons), empty state, error state with retry action, and role-based action visibility cleanly.
3. All financial tables use `tabular-nums` alignment and explicit currency/unit formatting.

---

## 6. Git Commit Discipline
- Progressive, meaningful commits per completed chunk/module (never a single bulk commit at the end).
- Commit format: `feat(module): concise description` / `fix(module): ...` / `test(module): ...` / `docs(docx): ...`.
- Never commit `.env`, API keys, credentials, or local debug artifacts.
