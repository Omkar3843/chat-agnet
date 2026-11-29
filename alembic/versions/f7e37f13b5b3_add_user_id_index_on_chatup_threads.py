"""add user_id index on chatup_threads

Revision ID: f7e37f13b5b3
Revises: 8788b1e6c5b6
Create Date: 2026-11-29 12:14:40.948940

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f7e37f13b5b3'
down_revision: Union[str, Sequence[str], None] = '8788b1e6c5b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index("ix_chatup_threads_user_id", "chatup_threads", ["user_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_chatup_threads_user_id", table_name="chatup_threads")
