"""add users and email verification

Revision ID: 9bb5ba9f4ef0
Revises: 0cf0a5fd1280
Create Date: 2026-01-02 19:06:13.907887

"""
from sqlalchemy.dialects import postgresql
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9bb5ba9f4ef0'
down_revision: Union[str, Sequence[str], None] = '0cf0a5fd1280'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    userrole_enum = postgresql.ENUM(
        'vendor',
        'customer',
        name='userrole'
    )
    userrole_enum.create(op.get_bind(), checkfirst=True)

    op.add_column(
        'users',
        sa.Column('role', userrole_enum, nullable=False)
    )

    op.create_table(
        'email_verification_tokens',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('token', sa.String(), nullable=False),
        sa.Column('expires_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    op.create_index(
        'ix_email_verification_tokens_token',
        'email_verification_tokens',
        ['token'],
        unique=True
    )


def downgrade():
    op.drop_index(
        'ix_email_verification_tokens_token',
        table_name='email_verification_tokens'
    )
    op.drop_table('email_verification_tokens')

    op.drop_column('users', 'role')

    userrole_enum = postgresql.ENUM(
        'vendor',
        'customer',
        name='userrole'
    )
    userrole_enum.drop(op.get_bind(), checkfirst=True)
