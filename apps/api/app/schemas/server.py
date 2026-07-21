import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, IPvAnyAddress

from app.models.server import OSType, ServerStatus


class ServerBase(BaseModel):
    name: str
    hostname: str
    ip_address: IPvAnyAddress
    os_type: OSType
    os_version: str | None = None


class ServerCreate(ServerBase):
    pass


class ServerUpdate(BaseModel):
    name: str | None = None
    hostname: str | None = None
    ip_address: IPvAnyAddress | None = None
    os_type: OSType | None = None
    os_version: str | None = None
    is_active: bool | None = None


class ServerOut(ServerBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: ServerStatus
    is_active: bool
    created_at: datetime
    updated_at: datetime
    # Live values from the Redis cache (see servers.py) — None if no recent metric arrived
    cpu_percent: float | None = None
    ram_percent: float | None = None
    disk_percent: float | None = None
    # Capacity, populated by the collector on each successful poll
    ram_total_gb: float | None = None
    disk_total_gb: float | None = None
    uptime_seconds: float | None = None
    network_rx_bytes_sec: float | None = None
    network_tx_bytes_sec: float | None = None
