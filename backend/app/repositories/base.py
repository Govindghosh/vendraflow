from typing import TypeVar
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import TenantIsolationError

ModelT = TypeVar("ModelT")


class TenantRepository[ModelT]:
    """Base repository enforcing mandatory organization_id filtering on all tenant queries."""

    def __init__(self, db: Session, model: type[ModelT]) -> None:
        self.db = db
        self.model = model

    @staticmethod
    def _require_org_id(
        organization_id: UUID | None, allow_cross_tenant: bool = False
    ) -> UUID | None:
        if organization_id is None and not allow_cross_tenant:
            raise TenantIsolationError(
                "organization_id is mandatory for tenant-scoped repository operations."
            )
        return organization_id

    def base_query(self, organization_id: UUID | None, allow_cross_tenant: bool = False):
        org_id = self._require_org_id(organization_id, allow_cross_tenant=allow_cross_tenant)
        stmt = select(self.model)
        if org_id is not None:
            stmt = stmt.where(getattr(self.model, "organization_id") == org_id)
        return stmt

    def get_by_id(
        self,
        organization_id: UUID | None,
        entity_id: UUID,
        allow_cross_tenant: bool = False,
    ) -> ModelT | None:
        stmt = self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant).where(
            getattr(self.model, "id") == entity_id
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_paginated(
        self,
        organization_id: UUID | None,
        page: int = 1,
        page_size: int = 20,
        allow_cross_tenant: bool = False,
    ) -> tuple[list[ModelT], int]:
        org_id = self._require_org_id(organization_id, allow_cross_tenant=allow_cross_tenant)
        count_stmt = select(func.count()).select_from(self.model)
        if org_id is not None:
            count_stmt = count_stmt.where(getattr(self.model, "organization_id") == org_id)
        total = int(self.db.execute(count_stmt).scalar_one())

        offset = max(0, (page - 1) * page_size)
        stmt = self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant).offset(
            offset
        ).limit(page_size)
        items = list(self.db.execute(stmt).scalars().all())
        return items, total
