"""Add index_progress column to repositories
Revision ID: b2c3d4e5f6a7
Revises: a8dc2a89e1c5
Create Date: 2026-09-15 06:30:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
# revision identifiers, used by Alembic.
revision: str = 'b2c3d4e5f6a7'
down_revision: Union[str, Sequence[str], None] = 'a8dc2a89e1c5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None
def upgrade() -> None:
    op.add_column('repositories', sa.Column('index_progress', sa.Integer(), server_default=sa.text('0'), nullable=False))
def downgrade() -> None:
    op.drop_column('repositories', 'index_progress')