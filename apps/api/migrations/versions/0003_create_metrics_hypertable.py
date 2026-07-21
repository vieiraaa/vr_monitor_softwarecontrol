"""create metrics_snapshots hypertable

Revision ID: 0003
Revises: 0002
Create Date: 2026-07-16

"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")

    op.create_table(
        "metrics_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "server_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("servers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "ts", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("cpu_percent", sa.Float(), nullable=True),
        sa.Column("ram_percent", sa.Float(), nullable=True),
        sa.Column("disk_percent", sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint("id", "ts"),
    )
    op.create_index("ix_metrics_server_ts", "metrics_snapshots", ["server_id", "ts"])

    # Turns the table into a TimescaleDB hypertable, partitioned by time
    op.execute("SELECT create_hypertable('metrics_snapshots', 'ts', if_not_exists => TRUE)")

    # Fase 3 decision: keep only 7 days of raw metrics, dropped automatically
    op.execute(
        "SELECT add_retention_policy('metrics_snapshots', INTERVAL '7 days', "
        "if_not_exists => TRUE)"
    )


def downgrade() -> None:
    op.execute("SELECT remove_retention_policy('metrics_snapshots', if_exists => TRUE)")
    op.drop_index("ix_metrics_server_ts", table_name="metrics_snapshots")
    op.drop_table("metrics_snapshots")
