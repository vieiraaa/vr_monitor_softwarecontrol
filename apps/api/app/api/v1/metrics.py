import json
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, verify_service_token
from app.core.redis import redis_client
from app.db.session import get_db
from app.models.metric import MetricSnapshot
from app.models.server import Server, ServerStatus
from app.schemas.metric import MetricIngest, MetricOut
from app.services.alerts import evaluate_rules

router = APIRouter(tags=["metrics"])

# ~3x the collector's default polling interval (10s) — if no fresher key
# exists in Redis, the dashboard treats the server as offline.
CACHE_TTL_SECONDS = 30


@router.post(
    "/internal/metrics/ingest",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(verify_service_token)],
)
async def ingest_metric(payload: MetricIngest, db: AsyncSession = Depends(get_db)) -> None:
    result = await db.execute(select(Server).where(Server.hostname == payload.hostname))
    server = result.scalar_one_or_none()
    if server is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown hostname")

    server.status = ServerStatus.online if payload.reachable else ServerStatus.offline

    if payload.reachable:
        # Capacity rarely changes — only overwrite when the collector actually sent it,
        # so an exporter that doesn't expose these metrics doesn't wipe a known value.
        if payload.ram_total_gb is not None:
            server.ram_total_gb = payload.ram_total_gb
        if payload.disk_total_gb is not None:
            server.disk_total_gb = payload.disk_total_gb

        db.add(
            MetricSnapshot(
                server_id=server.id,
                cpu_percent=payload.cpu_percent,
                ram_percent=payload.ram_percent,
                disk_percent=payload.disk_percent,
                uptime_seconds=payload.uptime_seconds,
                network_rx_bytes_sec=payload.network_rx_bytes_sec,
                network_tx_bytes_sec=payload.network_tx_bytes_sec,
            )
        )

        await redis_client.set(
            f"server:latest:{server.id}",
            json.dumps(
                {
                    "cpu_percent": payload.cpu_percent,
                    "ram_percent": payload.ram_percent,
                    "disk_percent": payload.disk_percent,
                    "uptime_seconds": payload.uptime_seconds,
                    "network_rx_bytes_sec": payload.network_rx_bytes_sec,
                    "network_tx_bytes_sec": payload.network_tx_bytes_sec,
                    "ts": datetime.now(timezone.utc).isoformat(),
                }
            ),
            ex=CACHE_TTL_SECONDS,
        )
    else:
        await redis_client.delete(f"server:latest:{server.id}")

    await evaluate_rules(
        db,
        server,
        {
            "cpu": payload.cpu_percent if payload.reachable else None,
            "ram": payload.ram_percent if payload.reachable else None,
            "disk": payload.disk_percent if payload.reachable else None,
            "status": "online" if payload.reachable else "offline",
        },
    )

    await db.commit()


@router.get(
    "/servers/{server_id}/metrics",
    response_model=list[MetricOut],
    dependencies=[Depends(get_current_user)],
)
async def get_server_metrics(
    server_id: uuid.UUID, hours: int = 24, db: AsyncSession = Depends(get_db)
) -> list[MetricSnapshot]:
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    result = await db.execute(
        select(MetricSnapshot)
        .where(MetricSnapshot.server_id == server_id, MetricSnapshot.ts >= since)
        .order_by(MetricSnapshot.ts)
    )
    return list(result.scalars().all())
