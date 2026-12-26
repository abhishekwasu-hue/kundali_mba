"""Yes/no answers about past periods (change order 11, S8)

Revision ID: 0020
Revises: 0019
"""

import sqlalchemy as sa
from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "past_period_answers",
        sa.Column("kundli_id", sa.String(32), sa.ForeignKey("kundlis.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("user_id", sa.String(32), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("answers_enc", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_past_period_answers_user_id", "past_period_answers", ["user_id"])


def downgrade() -> None:
    op.drop_table("past_period_answers")
