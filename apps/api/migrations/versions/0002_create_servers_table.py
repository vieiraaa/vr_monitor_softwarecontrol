"""create servers table

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-16

"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

os_type = postgresql.ENUM("windows", "linux", name="os_type", create_type=False)
server_status = postgresql.ENUM(
    "online", "offline", "warning", "unknown", name="server_status", create_type=False
)


def upgrade() -> None:
    bind = op.get_bind()
    os_type.create(bind, checkfirst=True)
    server_status.create(bind, checkfirst=True)

    op.create_table(
        "servers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("hostname", sa.String(length=255), nullable=False),
        sa.Column("ip_address", sa.String(length=45), nullable=False),
        sa.Column("os_type", os_type, nullable=False),
        sa.Column("os_version", sa.String(length=120), nullable=True),
        sa.Column(
            "status", server_status, nullable=False, server_default="unknown"
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_servers_hostname", "servers", ["hostname"], unique=True)
    op.create_index("ix_servers_ip_address", "servers", ["ip_address"], unique=True)
    op.create_index("ix_servers_status", "servers", ["status"])


def downgrade() -> None:
    op.drop_index("ix_servers_status", table_name="servers")
    op.drop_index("ix_servers_ip_address", table_name="servers")
    op.drop_index("ix_servers_hostname", table_name="servers")
    op.drop_table("servers")
    server_status.drop(op.get_bind(), checkfirst=True)
    os_type.drop(op.get_bind(), checkfirst=True)
