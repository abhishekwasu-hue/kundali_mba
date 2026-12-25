"""Uploaded kundlis (module upload)

Revision ID: 0019
Revises: 0018
"""

import sqlalchemy as sa
from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "kundli_uploads",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("user_id", sa.String(32), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("file", sa.LargeBinary()),
        sa.Column("file_type", sa.String(20)),
        sa.Column("pages", sa.Integer(), server_default="0", nullable=False),
        sa.Column("data_enc", sa.Text()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime()),
    )
    op.create_index("ix_kundli_uploads_user_id", "kundli_uploads", ["user_id"])
    op.create_index("ix_kundli_uploads_expires_at", "kundli_uploads", ["expires_at"])


def downgrade() -> None:
    op.drop_table("kundli_uploads")
