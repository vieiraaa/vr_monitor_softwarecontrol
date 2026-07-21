from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MetricIngest(BaseModel):
    hostname: str
    reachable: bool = True

    cpu_percent: float | None = None
    ram_percent: float | None = None
    disk_percent: float | None = None

    ram_total_gb: float | None = None
    disk_total_gb: float | None = None

    uptime_seconds: float | None = None

    network_rx_bytes_sec: float | None = None
    network_tx_bytes_sec: float | None = None


class MetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ts: datetime

    cpu_percent: float | None
    ram_percent: float | None
    disk_percent: float | None

    uptime_seconds: float | None

    network_rx_bytes_sec: float | None
    network_tx_bytes_sec: float | None