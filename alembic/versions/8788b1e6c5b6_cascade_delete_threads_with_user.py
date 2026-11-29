"""cascade delete threads with user

Revision ID: 8788b1e6c5b6
Revises: 42ca02e00e7c
Create Date: 2026-11-29 12:12:51.498774

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8788b1e6c5b6'
down_revision: Union[str, Sequence[str], None] = '42ca02e00e7c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


FK_NAME = "chatup_threads_user_id_fkey"


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint(FK_NAME, "chatup_threads", type_="foreignkey")
    op.create_foreign_key(
        FK_NAME,
        "chatup_threads",
        "users",
        ["user_id"],
        ["user_id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(FK_NAME, "chatup_threads", type_="foreignkey")
    op.create_foreign_key(
        FK_NAME,
        "chatup_threads",
        "users",
        ["user_id"],
        ["user_id"],
    )
