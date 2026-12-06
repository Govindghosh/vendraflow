# MC0.1.2 - Backend FastAPI Skeleton, Config, Redacting Logger & Health Route

**Module:** M0-foundation-infra | **Chunk:** C0.1-repo-docker-env

## 6-Layer Lifecycle Specification
1. **DB:** None (readiness query `SELECT 1` + pgvector check).
2. **Services (`backend/app/core/`):**
   - `config.py`: `Settings` (`DATABASE_URL`, `JWT_SECRET_KEY`, `AI_PROVIDER`, `GEMINI_API_KEY`, `GEMINI_PRIMARY_MODEL`, `GEMINI_FALLBACK_MODEL`, `AI_REQUEST_TIMEOUT_SECONDS`, `AI_MAX_RETRIES`, `MAX_UPLOAD_SIZE_MB`, `CORS_ORIGINS`).
   - `logging.py`: Structured JSON logger with `request_id` contextvar and redaction filter stripping `authorization`, `password`, `raw_text`, `document_body`, `api_key`.
   - `exceptions.py`: `AppError` hierarchy + FastAPI exception handlers emitting `{ "error": { "code", "message", "details" }, "meta": { "request_id" } }`.
3. **Controller (`backend/app/api/v1/health.py`):** Checks DB connectivity and `vector` extension status.
4. **Route:** `GET /api/v1/health` (public).
5. **Client API:** Used by `frontend` startup / health badge if needed.
6. **UI:** None directly.

## Verification Gate
- `uvicorn app.main:app` boots cleanly; `GET /api/v1/health` returns `200` with `{"data": {"status": "ok", "db": "up", "pgvector": "enabled"}}`.
