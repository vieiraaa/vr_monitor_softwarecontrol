import enum
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db.base import Base


class OSType(str, enum.Enum):
    windows = "windows"
    linux = "linux"


class ServerStatus(str, enum.Enum):
    online = "online"
    offline = "offline"
    warning = "warning"
    unknown = "unknown"


class Server(Base):
    __tablename__ = "servers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    hostname: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    ip_address: Mapped[str] = mapped_column(String(45), unique=True, index=True, nullable=False)
    os_type: Mapped[OSType] = mapped_column(SAEnum(OSType, name="os_type"), nullable=False)
    os_version: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[ServerStatus] = mapped_column(
        SAEnum(ServerStatus, name="server_status"),
        default=ServerStatus.unknown,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    # Populated by the collector from the exporter's raw byte counters — lets the
    # frontend show "usando 4 GB de 8 GB" instead of just a percentage.
    ram_total_gb: Mapped[float | None] = mapped_column(nullable=True)
    disk_total_gb: Mapped[float | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
