import json

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.redis import redis_client
from app.db.session import get_db
from app.models.server import Server

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def _average(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 1) if values else None


@router.get("/summary", dependencies=[Depends(get_current_user)])
async def summary(db: AsyncSession = Depends(get_db)) -> dict:
    result = await db.execute(select(Server).where(Server.is_active.is_(True)))
    servers = list(result.scalars().all())

    online = 0
    cpu_values: list[float] = []
    ram_values: list[float] = []
    disk_values: list[float] = []

    for server in servers:
        # A missing Redis key means no fresh ingest arrived recently (see CACHE_TTL_SECONDS
        # in metrics.py) — the server is treated as offline for the live dashboard view.
        cached = await redis_client.get(f"server:latest:{server.id}")
        if cached is None:
            continue
        data = json.loads(cached)
        online += 1
        if data.get("cpu_percent") is not None:
            cpu_values.append(data["cpu_percent"])
        if data.get("ram_percent") is not None:
            ram_values.append(data["ram_percent"])
        if data.get("disk_percent") is not None:
            disk_values.append(data["disk_percent"])

    total = len(servers)

    return {
        "total_servers": total,
        "servers_online": online,
        "servers_offline": total - online,
        "availability_percent": round((online / total) * 100, 1) if total else 0.0,
        "cpu_avg_percent": _average(cpu_values),
        "ram_avg_percent": _average(ram_values),
        "disk_avg_percent": _average(disk_values),
    }
