# MC0.2.1 - SQLAlchemy 2.0 Base, Alembic Migrations & Vector Extension

**Module:** M0-foundation-infra | **Chunk:** C0.2-database-core-migrations

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/db/base.py`, `session.py`, `alembic/`):**
   - `Base` declarative model with `UUIDMixin` (`id: UUID` primary key default `uuid4`) and `TimestampMixin` (`created_at`, `updated_at` UTC).
   - `TenantScopedMixin` adding `organization_id: UUID` (`ForeignKey("organizations.id", ondelete="CASCADE")`, `nullable=False`, `index=True`).
   - Initial Alembic migration `0001_enable_pgvector.py` executing `CREATE EXTENSION IF NOT EXISTS vector;`.
   - `get_db()` FastAPI dependency yielding SQLAlchemy session with safe rollback/close.
2. **Services / Controllers / Routes / UI:** Infrastructure consumed by all `M1`-`M8` models.

## Verification Gate
- `alembic upgrade head` runs cleanly against `pgvector/pgvector:pg16` with exit code 0.
