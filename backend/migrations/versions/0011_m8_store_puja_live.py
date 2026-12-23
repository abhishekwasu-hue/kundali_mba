"""store items, puja slots, live sessions and orders

Revision ID: 0011
Revises: 0010
"""

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def _id():
    return sa.Column("id", sa.String(32), primary_key=True)


def _col(name, kind, **kwargs):
    kwargs.setdefault("nullable", False)
    return sa.Column(name, kind, **kwargs)


def upgrade() -> None:
    text, num, when = sa.Text(), sa.Integer(), sa.DateTime()
    op.create_table(
        "store_items", _id(), _col("kind", sa.String(8)), _col("names", text), _col("about", text),
        _col("price_paise", num), _col("stock", num), _col("active", sa.Boolean()), _col("created_at", when),
    )  # fmt: skip
    op.create_table(
        "puja_slots", _id(), _col("item_id", sa.String(32)), _col("starts_at", when), _col("capacity", num),
        _col("booked", num),
    )  # fmt: skip
    op.create_table(
        "live_sessions", _id(), _col("titles", text), _col("about", text), _col("host_astrologer_id", sa.String(32)),
        _col("starts_at", when), _col("duration_minutes", num), _col("capacity", num), _col("booked", num),
        _col("price_paise", num), _col("play_product_id", sa.String(64)), _col("apple_product_id", sa.String(64)),
        _col("state", sa.String(10)), _col("created_at", when),
    )  # fmt: skip
    op.create_table(
        "store_orders", _id(), _col("user_id", sa.String(32)), _col("kind", sa.String(8)),
        _col("ref_id", sa.String(32)), _col("lines_enc", text), _col("address_enc", text, nullable=True),
        _col("total_paise", num), _col("status", sa.String(20)), _col("held", sa.Boolean()),
        _col("hold_until", when), _col("tracking", sa.String(120)), _col("delivered_at", when, nullable=True),
        _col("created_at", when), _col("cancelled_at", when, nullable=True), _col("closed_at", when, nullable=True),
        _col("return_reason_enc", text, nullable=True),
    )  # fmt: skip
    for table, column in (("puja_slots", "item_id"), ("puja_slots", "starts_at"),
                          ("live_sessions", "host_astrologer_id"), ("live_sessions", "starts_at"),
                          ("store_orders", "user_id"), ("store_orders", "ref_id"), ("store_orders", "hold_until")):  # fmt: skip
        op.create_index(f"ix_{table}_{column}", table, [column])


def downgrade() -> None:
    for table in ("store_orders", "live_sessions", "puja_slots", "store_items"):
        op.drop_table(table)
