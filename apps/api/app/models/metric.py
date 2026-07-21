import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db.base import Base


class MetricSnapshot(Base):
    __tablename__ = "metrics_snapshots"

    # Composite PK (id, ts): TimescaleDB requires the partitioning column (ts)
    # to be part of every primary key / unique constraint on a hypertable.
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    server_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("servers.id", ondelete="CASCADE"),
        nullable=False,
    )

    ts: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        primary_key=True,
        server_default=func.now(),
    )

    # Resource usage
    cpu_percent: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    ram_percent: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    disk_percent: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    # Server uptime
    uptime_seconds: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    # Network traffic
    network_rx_bytes_sec: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    network_tx_bytes_sec: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )