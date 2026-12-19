"""Add users created_at server default

Revision ID: 3027d7b3f45e
Revises: e42d3d8b11ec
Create Date: 2026-12-19 12:29:29.577954

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3027d7b3f45e'
down_revision = 'e42d3d8b11ec'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column('created_at',
               existing_type=sa.DateTime(),
               existing_nullable=False,
               server_default=sa.text('(CURRENT_TIMESTAMP)'))


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column('created_at',
               existing_type=sa.DateTime(),
               existing_nullable=False,
               server_default=None)