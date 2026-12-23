"""what a store purchase must be of, fixed when the order is made, and purchases that must not be delivered

Revision ID: 0012
Revises: 0011
"""

import sqlalchemy as sa
from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None

COLUMNS = (("store_product_id", sa.String(128), ""), ("store_base_plan", sa.String(64), ""),
           ("withheld", sa.Boolean(), sa.false()))  # fmt: skip


def upgrade() -> None:
    for name, kind, default in COLUMNS:
        op.add_column("payments", sa.Column(name, kind, nullable=False, server_default=default))


def downgrade() -> None:
    with op.batch_alter_table("payments") as table:
        for name, _, _ in COLUMNS:
            table.drop_column(name)
