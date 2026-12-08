"""initial migration

Revision ID: fbb975bb583a
Revises: 
Create Date: 2026-12-07 15:01:18.098608

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'fbb975bb583a'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.alter_column(
        'health_checks',
        'checked_at',
        existing_type=postgresql.TIMESTAMP(),
        nullable=False
    )

    op.create_unique_constraint(
        'uq_monitored_services_url',
        'monitored_services',
        ['url']
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint(
        'uq_monitored_services_url',
        'monitored_services',
        type_='unique'
    )

    op.alter_column(
        'health_checks',
        'checked_at',
        existing_type=postgresql.TIMESTAMP(),
        nullable=True
    )