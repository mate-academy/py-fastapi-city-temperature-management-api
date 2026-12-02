"""temperature int to float

Revision ID: ddfa3c256bb7
Revises: 4f05745ba93a
Create Date: 2026-12-01 21:04:28.990162

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ddfa3c256bb7'
down_revision: Union[str, Sequence[str], None] = '4f05745ba93a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    with op.batch_alter_table('temperature') as batch_op:
        batch_op.alter_column(
            'temperature',
            existing_type=sa.Integer(),
            type_=sa.Float(),
            existing_nullable=False,
        )


def downgrade() -> None:
    with op.batch_alter_table('temperature') as batch_op:
        batch_op.alter_column(
            'temperature',
            existing_type=sa.Float(),
            type_=sa.Integer(),
            existing_nullable=False,
        )
