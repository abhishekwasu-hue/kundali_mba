"""Puja partners, their earnings and payouts; shipping fee on store orders

Revision ID: 0014
Revises: 0012
"""

import sqlalchemy as sa
from alembic import op

revision = "0014"
down_revision = "0012"
branch_labels = None
depends_on = None


def _cols(*names, kind=sa.Integer):
    return [sa.Column(name, kind, nullable=False) for name in names]


def _id():
    return sa.Column("id", sa.String(32), primary_key=True)


def upgrade():
    op.add_column("store_items", sa.Column("partner_id", sa.String(32), nullable=False, server_default=""))
    op.add_column("store_orders", sa.Column("shipping_paise", sa.Integer, nullable=False, server_default="0"))
    op.add_column("store_orders", sa.Column("partner_id", sa.String(32), nullable=False, server_default=""))
    op.create_index("ix_store_orders_partner_id", "store_orders", ["partner_id"])
    op.create_table(
        "puja_partners", _id(), sa.Column("kind", sa.String(8), nullable=False),
        sa.Column("name", sa.String(120), nullable=False), *_cols("contact_enc", "bank_enc", kind=sa.Text),
        sa.Column("commission_bps", sa.Integer), sa.Column("active", sa.Boolean, nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )  # fmt: skip
    op.create_table(
        "partner_earnings", _id(), sa.Column("order_id", sa.String(32), nullable=False, unique=True),
        sa.Column("partner_id", sa.String(32), nullable=False),
        *_cols("gross_paise", "commission_paise", "net_paise", "reversed_paise", "paid_paise"),
        *_cols("available_at", "created_at", kind=sa.DateTime),
    )  # fmt: skip
    op.create_index("ix_partner_earnings_partner_id", "partner_earnings", ["partner_id"])
    op.create_index("ix_partner_earnings_available_at", "partner_earnings", ["available_at"])
    op.create_table(
        "partner_payouts", _id(), sa.Column("partner_id", sa.String(32), nullable=False),
        *_cols("amount_paise", "tds_paise", "tcs_paise"), sa.Column("status", sa.String(10), nullable=False),
        sa.Column("reference", sa.String(64), nullable=False), sa.Column("return_reference", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )  # fmt: skip
    op.create_index("ix_partner_payouts_partner_id", "partner_payouts", ["partner_id"])
    op.create_index("ix_partner_payouts_status", "partner_payouts", ["status"])
    paid = sa.text("status = 'paid'")
    op.create_index("ux_partner_payouts_paid_reference", "partner_payouts", ["reference"], unique=True,
                    sqlite_where=paid, postgresql_where=paid)  # fmt: skip
    op.create_table(
        "partner_payout_items", sa.Column("payout_id", sa.String(32), primary_key=True),
        sa.Column("earning_id", sa.String(32), primary_key=True), *_cols("amount_paise"),
    )  # fmt: skip


def downgrade():
    for table in ("partner_payout_items", "partner_payouts", "partner_earnings", "puja_partners"):
        op.drop_table(table)
    op.drop_index("ix_store_orders_partner_id", "store_orders")
    with op.batch_alter_table("store_orders") as batch:
        batch.drop_column("partner_id")
        batch.drop_column("shipping_paise")
    with op.batch_alter_table("store_items") as batch:
        batch.drop_column("partner_id")
