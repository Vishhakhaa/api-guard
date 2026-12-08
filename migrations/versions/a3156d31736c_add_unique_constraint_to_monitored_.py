"""add unique constraint to monitored service url

Revision ID: a3156d31736c
Revises: 05d4a93559ed
Create Date: 2026-12-08 15:17:34.286023

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a3156d31736c'
down_revision: Union[str, Sequence[str], None] = '05d4a93559ed'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    pass


def downgrade() -> None:
    pass