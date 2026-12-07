from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.constants import (
    DEFAULT_PAGE_SIZE,
    SUPPLIER_COMPARE_WEIGHTS,
    SUPPLIER_HISTORY_LIMIT,
    SUPPLIER_RISK_DEFAULT_SCORE,
    SUPPLIER_RISK_SCORE_TABLE,
)
from app.core.exceptions import AppError, NotFoundError
from app.models.supplier import RiskLevel, Supplier
from app.repositories.supplier_repo import SupplierRepository
from app.schemas.supplier import (
    SupplierCompareItemDTO,
    SupplierCompareResponseDTO,
    SupplierCreate,
    SupplierDetailDTO,
    SupplierDTO,
    SupplierHistorySummaryDTO,
    SupplierUpdate,
)


def list_suppliers(
    db: Session,
    *,
    organization_id: UUID | None,
    allow_cross_tenant: bool = False,
    q: str | None = None,
    category: str | None = None,
    min_rating: Decimal | None = None,
    payment_terms: str | None = None,
    risk_level: RiskLevel | None = None,
    is_active: bool | None = None,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
) -> tuple[list[Supplier], int]:
    repo = SupplierRepository(db)
    return repo.search_suppliers(
        organization_id,
        q=q,
        category=category,
        min_rating=min_rating,
        payment_terms=payment_terms,
        risk_level=risk_level,
        is_active=is_active,
        page=page,
        page_size=page_size,
        allow_cross_tenant=allow_cross_tenant,
    )


def create_supplier(
    db: Session, *, organization_id: UUID, payload: SupplierCreate
) -> Supplier:
    repo = SupplierRepository(db)
    normalized_code = payload.code.strip().upper()
    if repo.get_by_code(organization_id, normalized_code) is not None:
        raise AppError(
            "DUPLICATE_SUPPLIER_CODE",
            f"Supplier code '{normalized_code}' already exists in this organization.",
            status_code=409,
        )

    supplier = Supplier(
        organization_id=organization_id,
        name=payload.name.strip(),
        code=normalized_code,
        contact_name=payload.contact_name.strip(),
        contact_email=payload.contact_email.strip().lower(),
        contact_phone=payload.contact_phone.strip(),
        categories=[c.strip() for c in payload.categories if c.strip()],
        supplied_products=[p.model_dump(mode="json") for p in payload.supplied_products],
        payment_terms=payload.payment_terms.strip(),
        default_lead_time_days=payload.default_lead_time_days,
        delivery_performance_score=payload.delivery_performance_score,
        quality_rating=payload.quality_rating,
        risk_level=payload.risk_level,
        notes=payload.notes.strip(),
        is_active=True,
    )
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


def get_supplier_detail(
    db: Session,
    *,
    organization_id: UUID | None,
    supplier_id: UUID,
    allow_cross_tenant: bool = False,
) -> SupplierDetailDTO:
    from sqlalchemy import select

    from app.models.purchase_order import PurchaseOrder
    from app.models.quotation import SupplierQuotation

    repo = SupplierRepository(db)
    supplier = repo.get_by_id(
        organization_id, supplier_id, allow_cross_tenant=allow_cross_tenant
    )
    if supplier is None:
        raise NotFoundError("Supplier not found.")

    q_stmt = (
        select(SupplierQuotation)
        .where(
            SupplierQuotation.organization_id == supplier.organization_id,
            SupplierQuotation.supplier_id == supplier.id,
        )
        .order_by(SupplierQuotation.created_at.desc())
        .limit(SUPPLIER_HISTORY_LIMIT)
    )
    quotes = list(db.execute(q_stmt).scalars().all())

    po_stmt = (
        select(PurchaseOrder)
        .where(
            PurchaseOrder.organization_id == supplier.organization_id,
            PurchaseOrder.supplier_id == supplier.id,
        )
        .order_by(PurchaseOrder.issued_at.desc())
        .limit(SUPPLIER_HISTORY_LIMIT)
    )
    pos = list(db.execute(po_stmt).scalars().all())
    total_spend = sum((Decimal(str(p.grand_total)) for p in pos), Decimal("0.00"))

    history = SupplierHistorySummaryDTO(
        total_quotations=len(quotes),
        total_purchase_orders=len(pos),
        total_spend=total_spend.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        recent_quotations=[
            {
                "id": str(q.id),
                "file_name": q.file_name,
                "grand_total": (q.deterministic_totals or {}).get("grand_total", "0.00"),
                "created_at": q.created_at.isoformat(),
            }
            for q in quotes[:5]
        ],
        recent_purchase_orders=[
            {
                "id": str(p.id),
                "po_number": p.po_number,
                "grand_total": str(p.grand_total),
                "status": p.status.value,
                "issued_at": p.issued_at.isoformat(),
            }
            for p in pos[:5]
        ],
    )
    return SupplierDetailDTO(
        supplier=SupplierDTO.model_validate(supplier),
        history=history,
    )


def update_supplier(
    db: Session,
    *,
    organization_id: UUID,
    supplier_id: UUID,
    payload: SupplierUpdate,
) -> Supplier:
    repo = SupplierRepository(db)
    supplier = repo.get_by_id(organization_id, supplier_id)
    if supplier is None:
        raise NotFoundError("Supplier not found.")

    if payload.name is not None:
        supplier.name = payload.name.strip()
    if payload.contact_name is not None:
        supplier.contact_name = payload.contact_name.strip()
    if payload.contact_email is not None:
        supplier.contact_email = payload.contact_email.strip().lower()
    if payload.contact_phone is not None:
        supplier.contact_phone = payload.contact_phone.strip()
    if payload.categories is not None:
        supplier.categories = [c.strip() for c in payload.categories if c.strip()]
    if payload.supplied_products is not None:
        supplier.supplied_products = [
            p.model_dump(mode="json") for p in payload.supplied_products
        ]
    if payload.payment_terms is not None:
        supplier.payment_terms = payload.payment_terms.strip()
    if payload.default_lead_time_days is not None:
        supplier.default_lead_time_days = payload.default_lead_time_days
    if payload.delivery_performance_score is not None:
        supplier.delivery_performance_score = payload.delivery_performance_score
    if payload.quality_rating is not None:
        supplier.quality_rating = payload.quality_rating
    if payload.risk_level is not None:
        supplier.risk_level = payload.risk_level
    if payload.is_active is not None:
        supplier.is_active = payload.is_active
    if payload.notes is not None:
        supplier.notes = payload.notes.strip()

    db.commit()
    db.refresh(supplier)
    return supplier


def compare_suppliers_profiles(
    db: Session,
    *,
    organization_id: UUID | None,
    supplier_ids: list[UUID],
    allow_cross_tenant: bool = False,
) -> SupplierCompareResponseDTO:
    repo = SupplierRepository(db)
    suppliers = repo.get_many_by_ids(
        organization_id, supplier_ids, allow_cross_tenant=allow_cross_tenant
    )
    if len(suppliers) < 2:
        raise NotFoundError("At least 2 authorized suppliers are required for comparison.")

    risk_bonus_map = {
        RiskLevel.LOW: SUPPLIER_RISK_SCORE_TABLE["low"],
        RiskLevel.MEDIUM: SUPPLIER_RISK_SCORE_TABLE["medium"],
        RiskLevel.HIGH: SUPPLIER_RISK_SCORE_TABLE["high"],
    }
    min_lead = min(s.default_lead_time_days for s in suppliers)

    scored: list[tuple[Supplier, Decimal]] = []
    for s in suppliers:
        rating_pct = (Decimal(str(s.quality_rating)) / Decimal("5")) * Decimal("100")
        delivery_pct = Decimal(str(s.delivery_performance_score))
        lead_pct = (Decimal(min_lead) / Decimal(max(1, s.default_lead_time_days))) * Decimal("100")
        risk_pct = risk_bonus_map.get(s.risk_level, SUPPLIER_RISK_DEFAULT_SCORE)

        composite = (
            rating_pct * SUPPLIER_COMPARE_WEIGHTS["rating"]
            + delivery_pct * SUPPLIER_COMPARE_WEIGHTS["delivery"]
            + lead_pct * SUPPLIER_COMPARE_WEIGHTS["lead"]
            + risk_pct * SUPPLIER_COMPARE_WEIGHTS["risk"]
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        scored.append((s, composite))

    scored.sort(key=lambda pair: pair[1], reverse=True)
    items = [
        SupplierCompareItemDTO(
            supplier=SupplierDTO.model_validate(s),
            composite_profile_score=score,
            rank=idx + 1,
        )
        for idx, (s, score) in enumerate(scored)
    ]
    return SupplierCompareResponseDTO(
        items=items,
        best_overall_supplier_id=items[0].supplier.id,
    )
