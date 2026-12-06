"""Create suppliers table.

Revision ID: 0003_m2_suppliers
Revises: 0002_m1_orgs_users
Create Date: 2026-12-06
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_m2_suppliers"
down_revision: str | None = "0002_m1_orgs_users"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "suppliers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("code", sa.String(length=48), nullable=False),
        sa.Column("contact_name", sa.String(length=140), nullable=False),
        sa.Column("contact_email", sa.String(length=255), nullable=False),
        sa.Column("contact_phone", sa.String(length=40), nullable=False, server_default=""),
        sa.Column(
            "categories",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "supplied_products",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("payment_terms", sa.String(length=64), nullable=False, server_default="Net 30"),
        sa.Column("default_lead_time_days", sa.Integer(), nullable=False, server_default="14"),
        sa.Column(
            "delivery_performance_score",
            sa.Numeric(precision=5, scale=2),
            nullable=False,
            server_default="90.00",
        ),
        sa.Column(
            "quality_rating",
            sa.Numeric(precision=3, scale=2),
            nullable=False,
            server_default="4.20",
        ),
        sa.Column("risk_level", sa.String(length=24), nullable=False, server_default="low"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("organization_id", "code", name="uq_suppliers_org_code"),
    )
    op.create_index("ix_suppliers_organization_id", "suppliers", ["organization_id"])
    op.create_index("ix_suppliers_name", "suppliers", ["name"])
    op.create_index("ix_suppliers_code", "suppliers", ["code"])
    op.create_index("ix_suppliers_risk_level", "suppliers", ["risk_level"])
    op.create_index("ix_suppliers_is_active", "suppliers", ["is_active"])


def downgrade() -> None:
    op.drop_table("suppliers")
