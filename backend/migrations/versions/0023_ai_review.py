"""The check of premium reports by Claude

Revision ID: 0023
Revises: 0022
"""

import sqlalchemy as sa
from alembic import op

revision = "0023"
down_revision = "0022"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ai_review_spend",
        sa.Column("month", sa.String(length=7), nullable=False),
        sa.Column("cost_inr", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("month"),
    )
    with op.batch_alter_table("report_orders") as table:
        table.add_column(sa.Column("review_state", sa.String(length=8), server_default="", nullable=False))
        table.add_column(sa.Column("review_at", sa.DateTime(), nullable=True))
        table.add_column(sa.Column("review_enc", sa.Text(), nullable=True))
        table.add_column(sa.Column("review_cost_inr", sa.Float(), server_default="0", nullable=False))


def downgrade() -> None:
    with op.batch_alter_table("report_orders") as table:
        for name in ("review_cost_inr", "review_enc", "review_at", "review_state"):
            table.drop_column(name)
    op.drop_table("ai_review_spend")
