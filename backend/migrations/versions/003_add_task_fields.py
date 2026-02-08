"""Add description, priority, and due_date fields to tasks table

Revision ID: 003
Revises: 002
Create Date: 2026-01-29 01:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add description column
    op.add_column('tasks', sa.Column('description', sa.Text(), nullable=True))

    # Add priority column
    op.add_column('tasks', sa.Column('priority', sa.String(length=50), nullable=True))

    # Add due_date column
    op.add_column('tasks', sa.Column('due_date', sa.Date(), nullable=True))


def downgrade() -> None:
    # Drop columns in reverse order
    op.drop_column('tasks', 'due_date')
    op.drop_column('tasks', 'priority')
    op.drop_column('tasks', 'description')
