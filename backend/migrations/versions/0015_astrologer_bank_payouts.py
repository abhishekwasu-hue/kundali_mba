"""Astrologer payouts by bank transfer: bank details, PAN, payout method and the return reference

Revision ID: 0015
Revises: 0014
"""

import sqlalchemy as sa
from alembic import op

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("astrologers", sa.Column("bank_enc", sa.Text))
    op.add_column("astrologers", sa.Column("pan_enc", sa.Text))
    op.add_column("payouts", sa.Column("method", sa.String(5), nullable=False, server_default="route"))
    op.add_column("payouts", sa.Column("return_reference", sa.String(64), nullable=False, server_default=""))
    op.add_column("payouts", sa.Column("export_enc", sa.Text))
    bank = sa.text("method = 'bank'")
    op.create_index("ux_payouts_bank_utr", "payouts", ["provider_ref"], unique=True, sqlite_where=bank,
                    postgresql_where=bank)  # fmt: skip


def downgrade():
    op.drop_index("ux_payouts_bank_utr", "payouts")
    with op.batch_alter_table("payouts") as batch:
        batch.drop_column("export_enc")
        batch.drop_column("return_reference")
        batch.drop_column("method")
    with op.batch_alter_table("astrologers") as batch:
        batch.drop_column("pan_enc")
        batch.drop_column("bank_enc")
