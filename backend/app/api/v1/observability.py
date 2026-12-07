from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_tenant, require_roles
from app.core.constants import MAX_PAGE_SIZE_LIMIT, OBSERVABILITY_PAGE_SIZE
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.dashboard_obs import AIExecutionLogDTO
from app.services.observability_service import list_observability_logs

router = APIRouter(prefix="/observability", tags=["AI Observability"])


@router.get("/logs")
def get_observability_logs(
    agent_name: str | None = Query(default=None),
    model_name: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    injection_flagged: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=OBSERVABILITY_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE_LIMIT),
    current_user: User = Depends(
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.PROCUREMENT_MANAGER,
            UserRole.APPROVER,
        )
    ),
    tenant_id: UUID | None = Depends(get_current_tenant),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    logs, total, summary = list_observability_logs(
        db,
        organization_id=tenant_id,
        allow_cross_tenant=allow_global,
        agent_name=agent_name,
        model_name=model_name,
        status=status_filter,
        injection_flagged=injection_flagged,
        page=page,
        page_size=page_size,
    )
    return {
        "data": {
            "summary": summary.model_dump(mode="json"),
            "logs": [AIExecutionLogDTO.model_validate(r).model_dump(mode="json") for r in logs],
        },
        "meta": {
            "request_id": request_id_ctx.get(),
            "page": page,
            "page_size": page_size,
            "total": total,
        },
    }
