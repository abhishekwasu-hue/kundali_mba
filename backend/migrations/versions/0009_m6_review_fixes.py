"""m6 review fixes: refund call claims, staff-started deletions

Revision ID: 0009
Revises: 0008
"""

import sqlalchemy as sa
from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("refunds", sa.Column("claimed_until", sa.DateTime(), nullable=True))
    op.add_column("refunds", sa.Column("answer_unknown", sa.Boolean(), server_default="0", nullable=False))
    op.add_column("users", sa.Column("delete_by_staff", sa.Boolean(), server_default="0", nullable=False))
    # a refund still open with no provider id may have been asked for without an answer: ask before closing
    refunds = sa.table("refunds", sa.column("status"), sa.column("provider_refund_id"), sa.column("rejections"),
                       sa.column("answer_unknown", sa.Boolean()))  # fmt: skip
    op.execute(refunds.update().where(refunds.c.status == "pending", refunds.c.provider_refund_id.is_(None),
                                      refunds.c.rejections == 0).values(answer_unknown=True))  # fmt: skip


def downgrade() -> None:
    op.drop_column("users", "delete_by_staff")
    op.drop_column("refunds", "answer_unknown")
    op.drop_column("refunds", "claimed_until")
