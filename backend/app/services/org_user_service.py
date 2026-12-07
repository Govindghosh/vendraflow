from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import ADMIN_USER_PAGE_SIZE
from app.core.exceptions import AppError, ForbiddenError, NotFoundError
from app.core.security import hash_password
from app.models.organization import Organization
from app.models.user import User, UserRole
from app.repositories.base import TenantRepository
from app.schemas.admin import OrganizationCreate, OrganizationUpdate, UserCreate, UserUpdate


def list_organizations(db: Session, current_user: User) -> list[Organization]:
    if current_user.role == UserRole.SUPER_ADMIN:
        return list(db.execute(select(Organization).order_by(Organization.name)).scalars().all())
    return list(
        db.execute(
            select(Organization).where(Organization.id == current_user.organization_id)
        )
        .scalars()
        .all()
    )


def create_organization(db: Session, payload: OrganizationCreate) -> Organization:
    existing = db.execute(
        select(Organization).where(
            (Organization.slug == payload.slug.lower()) | (Organization.name == payload.name)
        )
    ).scalar_one_or_none()
    if existing is not None:
        raise AppError("DUPLICATE_ORGANIZATION", "Organization name or slug already exists.", 409)

    org = Organization(
        name=payload.name.strip(),
        slug=payload.slug.strip().lower(),
        industry=payload.industry.strip(),
        default_currency=payload.default_currency.strip().upper(),
        is_active=True,
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    return org


def update_organization(
    db: Session, org_id: UUID, payload: OrganizationUpdate
) -> Organization:
    org = db.execute(select(Organization).where(Organization.id == org_id)).scalar_one_or_none()
    if org is None:
        raise NotFoundError("Organization not found.")

    if payload.name is not None:
        org.name = payload.name.strip()
    if payload.industry is not None:
        org.industry = payload.industry.strip()
    if payload.default_currency is not None:
        org.default_currency = payload.default_currency.strip().upper()
    if payload.is_active is not None:
        org.is_active = payload.is_active

    db.commit()
    db.refresh(org)
    return org


def list_users(
    db: Session,
    *,
    tenant_id: UUID | None,
    current_user: User,
    page: int = 1,
    page_size: int = ADMIN_USER_PAGE_SIZE,
) -> tuple[list[User], int]:
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    repo = TenantRepository(db, User)
    count_stmt = select(func.count()).select_from(User)
    if not allow_global:
        target_org = tenant_id or current_user.organization_id
        count_stmt = count_stmt.where(User.organization_id == target_org)
        stmt = (
            repo.base_query(target_org)
            .order_by(User.created_at.desc())
            .offset(max(0, (page - 1) * page_size))
            .limit(page_size)
        )
    else:
        stmt = (
            repo.base_query(None, allow_cross_tenant=True)
            .order_by(User.created_at.desc())
            .offset(max(0, (page - 1) * page_size))
            .limit(page_size)
        )

    total = int(db.execute(count_stmt).scalar_one())
    items = list(db.execute(stmt).scalars().all())
    return items, total


def create_user(
    db: Session,
    *,
    current_user: User,
    tenant_id: UUID | None,
    payload: UserCreate,
) -> User:
    if current_user.role != UserRole.SUPER_ADMIN:
        if payload.role == UserRole.SUPER_ADMIN:
            raise ForbiddenError("Organization admins cannot assign the super_admin role.")
        if (
            payload.organization_id is not None
            and payload.organization_id != current_user.organization_id
        ):
            raise ForbiddenError("Cannot create users inside another organization.")
        target_org_id = current_user.organization_id
    else:
        target_org_id = payload.organization_id or tenant_id or current_user.organization_id

    org = db.execute(
        select(Organization).where(Organization.id == target_org_id)
    ).scalar_one_or_none()
    if org is None:
        raise NotFoundError("Target organization not found.")

    normalized_email = payload.email.strip().lower()
    existing = db.execute(select(User).where(User.email == normalized_email)).scalar_one_or_none()
    if existing is not None:
        raise AppError("DUPLICATE_EMAIL", "A user with this email already exists.", 409)

    user = User(
        organization_id=target_org_id,
        email=normalized_email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=payload.role,
        department=payload.department.strip(),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(
    db: Session,
    *,
    current_user: User,
    tenant_id: UUID | None,
    user_id: UUID,
    payload: UserUpdate,
) -> User:
    repo = TenantRepository(db, User)
    allow_global = current_user.role == UserRole.SUPER_ADMIN and tenant_id is None
    scoped_org = None if allow_global else (tenant_id or current_user.organization_id)
    user = repo.get_by_id(scoped_org, user_id, allow_cross_tenant=allow_global)
    if user is None:
        raise NotFoundError("User not found.")

    if current_user.role != UserRole.SUPER_ADMIN and payload.role == UserRole.SUPER_ADMIN:
        raise ForbiddenError("Organization admins cannot assign the super_admin role.")

    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.role is not None:
        user.role = payload.role
    if payload.department is not None:
        user.department = payload.department.strip()
    if payload.is_active is not None:
        user.is_active = payload.is_active

    db.commit()
    db.refresh(user)
    return user
