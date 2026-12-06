from uuid import UUID

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, selectinload

from app.models.purchase_request import PRPriority, PRStatus, PurchaseRequest
from app.repositories.base import TenantRepository


class PurchaseRequestRepository(TenantRepository[PurchaseRequest]):
    """Tenant-enforced repository for Purchase Requests and child line items/history."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, PurchaseRequest)

    def search_prs(
        self,
        organization_id: UUID | None,
        *,
        requester_id: UUID | None = None,
        status: PRStatus | None = None,
        priority: PRPriority | None = None,
        department: str | None = None,
        q: str | None = None,
        page: int = 1,
        page_size: int = 20,
        allow_cross_tenant: bool = False,
    ) -> tuple[list[PurchaseRequest], int]:
        stmt = self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
        select_count = func.count()

        filters = []
        if requester_id is not None:
            filters.append(PurchaseRequest.requester_id == requester_id)
        if status is not None:
            filters.append(PurchaseRequest.status == status)
        if priority is not None:
            filters.append(PurchaseRequest.priority == priority)
        if department:
            filters.append(PurchaseRequest.department.ilike(department.strip()))
        if q:
            pattern = f"%{q.strip()}%"
            filters.append(
                or_(
                    PurchaseRequest.title.ilike(pattern),
                    PurchaseRequest.pr_number.ilike(pattern),
                    PurchaseRequest.department.ilike(pattern),
                )
            )

        for cond in filters:
            stmt = stmt.where(cond)

        from sqlalchemy import select

        c_stmt = select(select_count).select_from(PurchaseRequest)
        if organization_id is not None:
            c_stmt = c_stmt.where(PurchaseRequest.organization_id == organization_id)
        for cond in filters:
            c_stmt = c_stmt.where(cond)
        total = int(self.db.execute(c_stmt).scalar_one())

        offset = max(0, (page - 1) * page_size)
        items = list(
            self.db.execute(
                stmt.order_by(PurchaseRequest.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
            .scalars()
            .all()
        )
        return items, total

    def get_detail_by_id(
        self,
        organization_id: UUID | None,
        pr_id: UUID,
        *,
        requester_id: UUID | None = None,
        allow_cross_tenant: bool = False,
    ) -> PurchaseRequest | None:
        stmt = (
            self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
            .where(PurchaseRequest.id == pr_id)
            .options(
                selectinload(PurchaseRequest.line_items),
                selectinload(PurchaseRequest.status_history),
            )
        )
        if requester_id is not None:
            stmt = stmt.where(PurchaseRequest.requester_id == requester_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def count_org_prs(self, organization_id: UUID) -> int:
        from sqlalchemy import select

        stmt = (
            select(func.count())
            .select_from(PurchaseRequest)
            .where(PurchaseRequest.organization_id == organization_id)
        )
        return int(self.db.execute(stmt).scalar_one())
