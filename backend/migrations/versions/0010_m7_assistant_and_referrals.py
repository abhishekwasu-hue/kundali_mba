"""assistant questions and spend, referrals

Revision ID: 0010
Revises: 0009
"""

import sqlalchemy as sa
from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def _owner(name="user_id", **kwargs):
    return sa.Column(name, sa.String(32), sa.ForeignKey("users.id", ondelete="CASCADE"), **kwargs)


def upgrade() -> None:
    op.create_table(
        "assistant_questions",
        sa.Column("id", sa.String(32), primary_key=True),
        _owner(nullable=False),
        sa.Column("profile_id", sa.String(32)),
        sa.Column("data_enc", sa.Text()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    for column in ("user_id", "profile_id", "created_at"):
        op.create_index(f"ix_assistant_questions_{column}", "assistant_questions", [column])
    op.create_table(
        "assistant_spend",
        sa.Column("month", sa.String(7), primary_key=True),
        sa.Column("cost_inr", sa.Float(), nullable=False),
    )
    op.create_table("referral_codes", _owner(primary_key=True), sa.Column("code", sa.String(12), nullable=False))
    op.create_index("ix_referral_codes_code", "referral_codes", ["code"], unique=True)
    op.create_table(
        "referrals",
        _owner(primary_key=True),
        _owner("referrer_id", nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_referrals_referrer_id", "referrals", ["referrer_id"])


def downgrade() -> None:
    for table in ("referrals", "referral_codes", "assistant_spend", "assistant_questions"):
        op.drop_table(table)
