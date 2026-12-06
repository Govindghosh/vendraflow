from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.supplier import RiskLevel, Supplier
from app.repositories.base import TenantRepository


class SupplierRepository(TenantRepository[Supplier]):
    """Tenant-enforced repository for Supplier profiles and search queries."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, Supplier)

    def search_suppliers(
        self,
        organization_id: UUID | None,
        *,
        q: str | None = None,
        category: str | None = None,
        min_rating: Decimal | None = None,
        payment_terms: str | None = None,
        risk_level: RiskLevel | None = None,
        is_active: bool | None = None,
        page: int = 1,
        page_size: int = 20,
        allow_cross_tenant: bool = False,
    ) -> tuple[list[Supplier], int]:
        stmt = self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)

        if q:
            pattern = f"%{q.strip()}%"
            stmt = stmt.where(
                or_(
                    Supplier.name.ilike(pattern),
                    Supplier.code.ilike(pattern),
                    Supplier.contact_name.ilike(pattern),
                    Supplier.contact_email.ilike(pattern),
                )
            )
        if min_rating is not None:
            stmt = stmt.where(Supplier.quality_rating >= min_rating)
        if payment_terms:
            stmt = stmt.where(Supplier.payment_terms.ilike(payment_terms.strip()))
        if risk_level is not None:
            stmt = stmt.where(Supplier.risk_level == risk_level)
        if is_active is not None:
            stmt = stmt.where(Supplier.is_active == is_active)

        all_matches = list(
            self.db.execute(
                stmt.order_by(Supplier.quality_rating.desc(), Supplier.name.asc())
            )
            .scalars()
            .all()
        )

        if category:
            target = category.strip().lower()
            all_matches = [
                s
                for s in all_matches
                if any(target in str(c).lower() for c in (s.categories or []))
            ]

        total = len(all_matches)
        offset = max(0, (page - 1) * page_size)
        return all_matches[offset : offset + page_size], total

    def get_by_code(self, organization_id: UUID, code: str) -> Supplier | None:
        stmt = self.base_query(organization_id).where(
            func.lower(Supplier.code) == code.strip().lower()
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_many_by_ids(
        self,
        organization_id: UUID | None,
        supplier_ids: list[UUID],
        allow_cross_tenant: bool = False,
    ) -> list[Supplier]:
        if not supplier_ids:
            return []
        stmt = self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant).where(
            Supplier.id.in_(supplier_ids)
        )
        return list(self.db.execute(stmt).scalars().all())
