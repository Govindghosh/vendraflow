from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_tenant, get_current_user
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.user import User
from app.services.dashboard_service import get_dashboard_summary

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_summary(
    current_user: User = Depends(get_current_user),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    summary = get_dashboard_summary(
        db, current_user=current_user, organization_id=tenant_id
    )
    return {
        "data": summary.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }
