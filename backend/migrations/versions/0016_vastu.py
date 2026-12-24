"""Vastu module: properties, their history, floor plans, compass readings and shares with experts

Revision ID: 0016
Revises: 0015
"""

import sqlalchemy as sa
from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def _col(name, kind, **kwargs):
    kwargs.setdefault("nullable", False)
    return sa.Column(name, kind, **kwargs)


def _key(name, target):
    return sa.Column(name, sa.String(32), sa.ForeignKey(target, ondelete="CASCADE"), nullable=False)


def _index(table, *columns):
    for column in columns:
        op.create_index(f"ix_{table}_{column}", table, [column])


def upgrade() -> None:
    text, num, when = sa.Text(), sa.Integer(), sa.DateTime()
    op.create_table(
        "vastu_properties", sa.Column("id", sa.String(32), primary_key=True), _key("user_id", "users.id"),
        _col("data_enc", text), _col("created_at", when), _col("updated_at", when),
    )  # fmt: skip
    _index("vastu_properties", "user_id", "updated_at")
    op.create_table(
        "vastu_property_changes", sa.Column("id", num, primary_key=True, autoincrement=True),
        _key("property_id", "vastu_properties.id"), _key("user_id", "users.id"), _col("fields", sa.String(300)),
        _col("changed_at", when),
    )  # fmt: skip
    _index("vastu_property_changes", "property_id", "user_id")
    op.create_table(
        "vastu_plans", sa.Column("id", sa.String(32), primary_key=True),
        _key("property_id", "vastu_properties.id"), _key("user_id", "users.id"), _col("floor", num),
        _col("version", num, server_default="0"), _col("data_enc", text, nullable=True),
        _col("image", sa.LargeBinary(), nullable=True), _col("image_type", sa.String(20), nullable=True),
        _col("updated_at", when), sa.UniqueConstraint("property_id", "floor"),
    )  # fmt: skip
    _index("vastu_plans", "property_id", "user_id")
    op.create_table(
        "vastu_readings", sa.Column("id", sa.String(32), primary_key=True),
        _key("property_id", "vastu_properties.id"), _key("user_id", "users.id"), _col("data_enc", text),
        _col("created_at", when),
    )  # fmt: skip
    _index("vastu_readings", "property_id", "user_id")
    op.create_table(
        "vastu_shares", sa.Column("session_id", sa.String(32), primary_key=True),
        _key("property_id", "vastu_properties.id"), _key("user_id", "users.id"),
        _col("astrologer_id", sa.String(32)), _col("snapshot_enc", text, nullable=True),
        _col("notes_enc", text, nullable=True), _col("consented_at", when),
        _col("withdrawn_at", when, nullable=True),
    )  # fmt: skip
    _index("vastu_shares", "property_id", "user_id", "astrologer_id")


def downgrade() -> None:
    for table in ("vastu_shares", "vastu_readings", "vastu_plans", "vastu_property_changes", "vastu_properties"):
        op.drop_table(table)
