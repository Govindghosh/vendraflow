from uuid import UUID

from sqlalchemy.orm import Session, selectinload

from app.models.quotation import PRSupportingAttachment, SupplierQuotation
from app.repositories.base import TenantRepository


class QuotationRepository(TenantRepository[SupplierQuotation]):
    """Tenant-enforced repository for SupplierQuotations."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, SupplierQuotation)

    def list_by_pr(
        self,
        organization_id: UUID | None,
        pr_id: UUID,
        allow_cross_tenant: bool = False,
    ) -> list[SupplierQuotation]:
        stmt = (
            self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
            .where(SupplierQuotation.purchase_request_id == pr_id)
            .options(selectinload(SupplierQuotation.line_items))
            .order_by(SupplierQuotation.created_at.desc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def get_with_lines(
        self,
        organization_id: UUID | None,
        quotation_id: UUID,
        allow_cross_tenant: bool = False,
    ) -> SupplierQuotation | None:
        stmt = (
            self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
            .where(SupplierQuotation.id == quotation_id)
            .options(selectinload(SupplierQuotation.line_items))
        )
        return self.db.execute(stmt).scalar_one_or_none()


class PRAttachmentRepository(TenantRepository[PRSupportingAttachment]):
    """Tenant-enforced repository for PR supporting file attachments."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, PRSupportingAttachment)

    def list_by_pr(
        self,
        organization_id: UUID | None,
        pr_id: UUID,
        allow_cross_tenant: bool = False,
    ) -> list[PRSupportingAttachment]:
        stmt = (
            self.base_query(organization_id, allow_cross_tenant=allow_cross_tenant)
            .where(PRSupportingAttachment.purchase_request_id == pr_id)
            .order_by(PRSupportingAttachment.created_at.desc())
        )
        return list(self.db.execute(stmt).scalars().all())
