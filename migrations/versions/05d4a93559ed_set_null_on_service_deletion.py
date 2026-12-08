"""set null on service deletion

Revision ID: 05d4a93559ed
Revises: cd6ae83a3010
Create Date: 2026-12-08 15:08:49.059477

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '05d4a93559ed'
down_revision: Union[str, Sequence[str], None] = 'cd6ae83a3010'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        'fk_health_checks_service',
        'health_checks',
        type_='foreignkey'
    )

    op.create_foreign_key(
        'fk_health_checks_service',
        'health_checks',
        'monitored_services',
        ['service_id'],
        ['id'],
        ondelete='SET NULL'
    )

def downgrade() -> None:
    op.drop_constraint(
        'fk_health_checks_service',
        'health_checks',
        type_='foreignkey'
    )

    op.create_foreign_key(
        'fk_health_checks_service',
        'health_checks',
        'monitored_services',
        ['service_id'],
        ['id']
    )