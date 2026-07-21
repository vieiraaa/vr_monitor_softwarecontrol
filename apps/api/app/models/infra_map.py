import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.server import ServerStatus


class NodeType(str, enum.Enum):
    internet = "internet"
    firewall = "firewall"
    switch = "switch"
    server = "server"
    vm = "vm"


class InfraMapNode(Base):
    __tablename__ = "infra_map_nodes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("infra_map_nodes.id", ondelete="SET NULL"), nullable=True
    )
    # Linked to a monitored server: status is computed live (see infra_map.py router).
    # Left null for unmonitored equipment (e.g. a firewall with no exporter) — for
    # those, `status` below is set manually by an admin.
    server_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("servers.id", ondelete="SET NULL"), nullable=True
    )
    type: Mapped[NodeType] = mapped_column(SAEnum(NodeType, name="infra_node_type"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[ServerStatus] = mapped_column(
        SAEnum(ServerStatus, name="server_status"), default=ServerStatus.unknown, nullable=False
    )
    position_x: Mapped[float | None] = mapped_column(Float, nullable=True)
    position_y: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
