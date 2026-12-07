from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import OBSERVABILITY_PAGE_SIZE
from app.models.ai_log import AIExecutionLog
from app.repositories.base import TenantRepository
from app.schemas.dashboard_obs import ObservabilitySummaryDTO


def list_observability_logs(
    db: Session,
    *,
    organization_id: UUID | None,
    allow_cross_tenant: bool = False,
    agent_name: str | None = None,
    model_name: str | None = None,
    status: str | None = None,
    injection_flagged: bool | None = None,
    page: int = 1,
    page_size: int = OBSERVABILITY_PAGE_SIZE,
) -> tuple[list[AIExecutionLog], int, ObservabilitySummaryDTO]:
    repo = TenantRepository(db, AIExecutionLog)
    stmt = repo.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
    all_stmt = repo.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)

    filters = []
    if agent_name:
        filters.append(AIExecutionLog.agent_name == agent_name.strip())
    if model_name:
        filters.append(AIExecutionLog.model_name == model_name.strip())
    if status:
        filters.append(AIExecutionLog.status == status.strip())
    if injection_flagged is not None:
        filters.append(AIExecutionLog.injection_flagged == injection_flagged)

    for cond in filters:
        stmt = stmt.where(cond)

    count_stmt = select(func.count()).select_from(AIExecutionLog)
    if organization_id is not None:
        count_stmt = count_stmt.where(AIExecutionLog.organization_id == organization_id)
    for cond in filters:
        count_stmt = count_stmt.where(cond)
    total = int(db.execute(count_stmt).scalar_one())

    offset = max(0, (page - 1) * page_size)
    logs = list(
        db.execute(
            stmt.order_by(AIExecutionLog.created_at.desc()).offset(offset).limit(page_size)
        )
        .scalars()
        .all()
    )

    all_rows = list(db.execute(all_stmt).scalars().all())
    tot_req = len(all_rows)
    summary = ObservabilitySummaryDTO(
        total_requests=tot_req,
        failed_requests=sum(1 for r in all_rows if r.status != "success"),
        fallback_count=sum(1 for r in all_rows if r.fallback_used),
        injection_flagged_count=sum(1 for r in all_rows if r.injection_flagged),
        total_tokens=sum(r.input_tokens + r.output_tokens for r in all_rows),
        total_cost_usd=sum(
            (Decimal(str(r.estimated_cost_usd)) for r in all_rows), Decimal("0.000000")
        ).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP),
        avg_latency_ms=round(sum(r.latency_ms for r in all_rows) / tot_req, 2)
        if tot_req > 0
        else 0.0,
    )
    return logs, total, summary
