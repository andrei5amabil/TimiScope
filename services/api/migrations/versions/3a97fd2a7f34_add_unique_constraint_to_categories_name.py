"""add unique constraint to categories name

Revision ID: 3a97fd2a7f34
Revises: 8e5415aa3cd9
Create Date: 2026-11-18 22:55:31.364666

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3a97fd2a7f34'
down_revision: Union[str, Sequence[str], None] = '8e5415aa3cd9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_unique_constraint("uq_categories_name", 'categories', ['name'])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("uq_categories_name", 'categories', type_='unique')
