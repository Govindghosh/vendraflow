from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.organization import Organization
from app.models.user import User, UserRole

DEMO_PASSWORD = get_settings().SEED_DEMO_PASSWORD


@dataclass(frozen=True)
class SeedOrgSpec:
    name: str
    slug: str
    industry: str
    default_currency: str


@dataclass(frozen=True)
class SeedUserSpec:
    org_slug: str
    email: str
    full_name: str
    role: UserRole
    department: str


DEMO_ORGS: list[SeedOrgSpec] = [
    SeedOrgSpec("Apex Manufacturing Corp", "apex-mfg", "Automotive Components", "USD"),
    SeedOrgSpec("Nova Industrial Systems", "nova-ind", "Heavy Machinery", "USD"),
    SeedOrgSpec("Vertex Robotics Ltd", "vertex-rob", "Industrial Automation", "USD"),
]

_SUP = UserRole.SUPER_ADMIN
_ADM = UserRole.ORG_ADMIN
_MGR = UserRole.PROCUREMENT_MANAGER
_APP = UserRole.APPROVER
_EMP = UserRole.EMPLOYEE

DEMO_USERS: list[SeedUserSpec] = [
    SeedUserSpec("apex-mfg", "superadmin@vendraflow.demo", "Aarav Mehta", _SUP, "Platform Ops"),
    # Apex Manufacturing (7 org users)
    SeedUserSpec("apex-mfg", "admin@apex.demo", "Riya Kapoor", _ADM, "Administration"),
    SeedUserSpec("apex-mfg", "manager@apex.demo", "Vikram Nair", _MGR, "Strategic Sourcing"),
    SeedUserSpec("apex-mfg", "approver@apex.demo", "Neha Deshmukh", _APP, "Finance Control"),
    SeedUserSpec("apex-mfg", "employee@apex.demo", "Rohan Kulkarni", _EMP, "CNC Production"),
    SeedUserSpec("apex-mfg", "employee2@apex.demo", "Priya Iyer", _EMP, "Quality Assurance"),
    SeedUserSpec("apex-mfg", "manager2@apex.demo", "Karan Verma", _MGR, "Raw Materials"),
    SeedUserSpec("apex-mfg", "approver2@apex.demo", "Sanjay Rao", _APP, "Operations VP"),
    # Nova Industrial Systems (7 org users)
    SeedUserSpec("nova-ind", "admin@nova.demo", "Meera Joshi", _ADM, "Administration"),
    SeedUserSpec("nova-ind", "manager@nova.demo", "Arjun Bansal", _MGR, "Global Sourcing"),
    SeedUserSpec("nova-ind", "approver@nova.demo", "Divya Menon", _APP, "Treasury"),
    SeedUserSpec("nova-ind", "employee@nova.demo", "Siddharth Bose", _EMP, "Assembly Line"),
    SeedUserSpec("nova-ind", "employee2@nova.demo", "Ananya Sen", _EMP, "Maintenance"),
    SeedUserSpec("nova-ind", "manager2@nova.demo", "Devansh Malhotra", _MGR, "Indirect Spend"),
    SeedUserSpec("nova-ind", "approver2@nova.demo", "Kavita Krishnan", _APP, "Plant Controller"),
    # Vertex Robotics Ltd (6 org users)
    SeedUserSpec("vertex-rob", "admin@vertex.demo", "Nikhil Chopra", _ADM, "Administration"),
    SeedUserSpec("vertex-rob", "manager@vertex.demo", "Tara Chatterjee", _MGR, "Hardware Sourcing"),
    SeedUserSpec("vertex-rob", "approver@vertex.demo", "Harish Patel", _APP, "Finance Director"),
    SeedUserSpec("vertex-rob", "employee@vertex.demo", "Ishaan Bhatia", _EMP, "Robotics R&D"),
    SeedUserSpec("vertex-rob", "employee2@vertex.demo", "Sneha Pillai", _EMP, "Electronics Lab"),
    SeedUserSpec("vertex-rob", "approver2@vertex.demo", "Pooja Reddy", _APP, "Compliance"),
]


def seed_demo_orgs_and_users(db: Session) -> dict[str, int]:
    """Idempotently seed 3 organizations and 21 users across all 5 roles."""
    org_map: dict[str, Organization] = {}
    orgs_created = 0
    for spec in DEMO_ORGS:
        org = db.execute(
            select(Organization).where(Organization.slug == spec.slug)
        ).scalar_one_or_none()
        if org is None:
            org = Organization(
                name=spec.name,
                slug=spec.slug,
                industry=spec.industry,
                default_currency=spec.default_currency,
                is_active=True,
            )
            db.add(org)
            db.flush()
            orgs_created += 1
        org_map[spec.slug] = org

    hashed = hash_password(DEMO_PASSWORD)
    users_created = 0
    for u_spec in DEMO_USERS:
        existing = db.execute(select(User).where(User.email == u_spec.email)).scalar_one_or_none()
        if existing is None:
            user = User(
                organization_id=org_map[u_spec.org_slug].id,
                email=u_spec.email,
                full_name=u_spec.full_name,
                password_hash=hashed,
                role=u_spec.role,
                department=u_spec.department,
                is_active=True,
            )
            db.add(user)
            users_created += 1

    db.commit()
    return {
        "orgs_created": orgs_created,
        "users_created": users_created,
        "total_orgs": len(DEMO_ORGS),
        "total_users": len(DEMO_USERS),
    }


if __name__ == "__main__":
    session = SessionLocal()
    try:
        summary = seed_demo_orgs_and_users(session)
        print(f"Seeded demo orgs and users: {summary}")
    finally:
        session.close()
