from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import request_id_ctx
from app.db.session import get_db

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict[str, object]:
    """Verify API, database connectivity, and pgvector extension availability."""
    settings = get_settings()
    db_status = "up"
    pgvector_status = "unknown"

    try:
        db.execute(text("SELECT 1"))
        if settings.DATABASE_URL.startswith("sqlite"):
            pgvector_status = "sqlite-test-mode"
        else:
            ext = db.execute(
                text("SELECT extname FROM pg_extension WHERE extname = 'vector'")
            ).scalar_one_or_none()
            pgvector_status = "enabled" if ext == "vector" else "disabled"
    except Exception:
        db_status = "down"
        pgvector_status = "unavailable"

    return {
        "data": {
            "status": "ok" if db_status == "up" else "degraded",
            "db": db_status,
            "pgvector": pgvector_status,
            "ai_provider": settings.AI_PROVIDER,
            "environment": settings.ENVIRONMENT,
        },
        "meta": {"request_id": request_id_ctx.get()},
    }
