"""create infra_map_nodes table

Revision ID: 0005
Revises: 0004
Create Date: 2026-07-17

"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

node_type = postgresql.ENUM(
    "internet", "firewall", "switch", "server", "vm", name="infra_node_type", create_type=False
)
# server_status already exists (created in migration 0002) — reuse it, don't recreate.
server_status = postgresql.ENUM(name="server_status", create_type=False)


def upgrade() -> None:
    node_type.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "infra_map_nodes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "parent_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("infra_map_nodes.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "server_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("servers.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("type", node_type, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("status", server_status, nullable=False, server_default="unknown"),
        sa.Column("position_x", sa.Float(), nullable=True),
        sa.Column("position_y", sa.Float(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_infra_map_nodes_parent_id", "infra_map_nodes", ["parent_id"])


def downgrade() -> None:
    op.drop_index("ix_infra_map_nodes_parent_id", table_name="infra_map_nodes")
    op.drop_table("infra_map_nodes")
    node_type.drop(op.get_bind(), checkfirst=True)
