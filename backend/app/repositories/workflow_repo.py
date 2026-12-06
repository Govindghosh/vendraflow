from uuid import UUID

from sqlalchemy.orm import Session, selectinload

from app.models.workflow import WorkflowRun
from app.repositories.base import TenantRepository


class WorkflowRepository(TenantRepository[WorkflowRun]):
    """Tenant-enforced repository for WorkflowRuns and WorkflowSteps."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, WorkflowRun)

    def list_runs(
        self,
        organization_id: UUID | None,
        *,
        purchase_request_id: UUID | None = None,
        status: str | None = None,
        page: int = 1,
        page_size: int = 25,
        allow_cross_tenant: bool = False,
    ) -> tuple[list[WorkflowRun], int]:
        from sqlalchemy import func, select

        stmt = self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
        c_stmt = select(func.count()).select_from(WorkflowRun)
        if organization_id is not None:
            c_stmt = c_stmt.where(WorkflowRun.organization_id == organization_id)

        if purchase_request_id is not None:
            stmt = stmt.where(WorkflowRun.purchase_request_id == purchase_request_id)
            c_stmt = c_stmt.where(WorkflowRun.purchase_request_id == purchase_request_id)
        if status:
            stmt = stmt.where(WorkflowRun.status == status)
            c_stmt = c_stmt.where(WorkflowRun.status == status)

        total = int(self.db.execute(c_stmt).scalar_one())
        offset = max(0, (page - 1) * page_size)
        items = list(
            self.db.execute(
                stmt.order_by(WorkflowRun.created_at.desc()).offset(offset).limit(page_size)
            )
            .scalars()
            .all()
        )
        return items, total

    def get_detail(
        self,
        organization_id: UUID | None,
        workflow_run_id: UUID,
        allow_cross_tenant: bool = False,
    ) -> WorkflowRun | None:
        stmt = (
            self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
            .where(WorkflowRun.id == workflow_run_id)
            .options(selectinload(WorkflowRun.steps))
        )
        return self.db.execute(stmt).scalar_one_or_none()
