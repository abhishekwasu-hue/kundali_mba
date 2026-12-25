"""A paid report order may be for a Vastu property

Revision ID: 0017
Revises: 0016
"""

import sqlalchemy as sa
from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("report_orders", sa.Column("property_id", sa.String(32), nullable=True))
    op.create_index("ix_report_orders_property_id", "report_orders", ["property_id"])


def downgrade() -> None:
    op.drop_index("ix_report_orders_property_id", table_name="report_orders")
    op.drop_column("report_orders", "property_id")
