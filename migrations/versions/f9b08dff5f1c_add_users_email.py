"""Add users email

Revision ID: f9b08dff5f1c
Revises: 4ceff64fe3d5
Create Date: 2026-12-20 02:28:24.368573

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f9b08dff5f1c'
down_revision = '4ceff64fe3d5'
branch_labels = None
depends_on = None


def upgrade():
    # 1. add as nullable so the 5 existing rows don't break
    op.add_column('users', sa.Column('email', sa.Text(), nullable=True))

    # 2. backfill a unique placeholder per existing user
    op.execute("UPDATE users SET email = 'user' || id || '@placeholder.local' WHERE email IS NULL")

    # 3. enforce NOT NULL and UNIQUE
    op.alter_column('users', 'email', existing_type=sa.Text(), nullable=False)
    op.create_unique_constraint('uq_users_email', 'users', ['email'])


def downgrade():
    op.drop_constraint('uq_users_email', 'users', type_='unique')
    op.drop_column('users', 'email')

    # ### end Alembic commands ###
