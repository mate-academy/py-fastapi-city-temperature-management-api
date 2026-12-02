"""make temperature non nullable

Revision ID: f2479a166989
Revises: ddfa3c256bb7
Create Date: 2026-12-02 22:13:48.904850

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f2479a166989'
down_revision: Union[str, Sequence[str], None] = 'ddfa3c256bb7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('temperature') as batch_op:
        batch_op.alter_column(
            'date_time',
            existing_type=sa.DateTime(),
            nullable=False
        )
    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('temperature') as batch_op:
        batch_op.alter_column(
            'date_time',
            existing_type=sa.DateTime(),
            nullable=True
        )
    # ### end Alembic commands ###
