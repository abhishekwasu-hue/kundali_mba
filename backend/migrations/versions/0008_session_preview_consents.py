"""preview consent before a consultation is accepted

Revision ID: 0008
Revises: 0006
"""

import sqlalchemy as sa
from alembic import op

revision = '0008'
down_revision = '0006'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('session_preview_consents',
    sa.Column('session_id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('profile_id', sa.String(length=32), nullable=True),
    sa.Column('version', sa.String(length=8), nullable=False),
    sa.Column('given_at', sa.DateTime(), nullable=False),
    sa.Column('withdrawn_at', sa.DateTime(), nullable=True),
    sa.PrimaryKeyConstraint('session_id')
    )
    op.create_index(op.f('ix_session_preview_consents_user_id'), 'session_preview_consents', ['user_id'],
                    unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_session_preview_consents_user_id'), table_name='session_preview_consents')
    op.drop_table('session_preview_consents')
