"""add ram/disk capacity columns to servers

Revision ID: 0007
Revises: 0006
Create Date: 2026-07-21

"""
from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("servers", sa.Column("ram_total_gb", sa.Float(), nullable=True))
    op.add_column("servers", sa.Column("disk_total_gb", sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column("servers", "disk_total_gb")
    op.drop_column("servers", "ram_total_gb")
