"""create alert_rules and alert_history tables

Revision ID: 0004
Revises: 0003
Create Date: 2026-07-17

"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

metric_type = postgresql.ENUM(
    "cpu", "ram", "disk", "status", name="alert_metric_type", create_type=False
)
operator_type = postgresql.ENUM("gt", "lt", "eq", name="alert_operator", create_type=False)
severity_type = postgresql.ENUM("warning", "critical", name="alert_severity", create_type=False)
alert_status_type = postgresql.ENUM("open", "resolved", name="alert_status", create_type=False)


def upgrade() -> None:
    bind = op.get_bind()
    metric_type.create(bind, checkfirst=True)
    operator_type.create(bind, checkfirst=True)
    severity_type.create(bind, checkfirst=True)
    alert_status_type.create(bind, checkfirst=True)

    op.create_table(
        "alert_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "server_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("servers.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("metric_type", metric_type, nullable=False),
        sa.Column("operator", operator_type, nullable=False, server_default="gt"),
        sa.Column("threshold", sa.Float(), nullable=True),
        sa.Column("severity", severity_type, nullable=False, server_default="warning"),
        sa.Column(
            "notify_emails",
            postgresql.ARRAY(sa.String()),
            nullable=False,
            server_default="{}",
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )

    op.create_table(
        "alert_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "rule_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("alert_rules.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "server_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("servers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "triggered_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("value_at_trigger", sa.Float(), nullable=True),
        sa.Column("status", alert_status_type, nullable=False, server_default="open"),
    )
    op.create_index(
        "ix_alert_history_rule_server_status",
        "alert_history",
        ["rule_id", "server_id", "status"],
    )
    op.create_index("ix_alert_history_status", "alert_history", ["status", "triggered_at"])


def downgrade() -> None:
    op.drop_index("ix_alert_history_status", table_name="alert_history")
    op.drop_index("ix_alert_history_rule_server_status", table_name="alert_history")
    op.drop_table("alert_history")
    op.drop_table("alert_rules")
    alert_status_type.drop(op.get_bind(), checkfirst=True)
    severity_type.drop(op.get_bind(), checkfirst=True)
    operator_type.drop(op.get_bind(), checkfirst=True)
    metric_type.drop(op.get_bind(), checkfirst=True)
