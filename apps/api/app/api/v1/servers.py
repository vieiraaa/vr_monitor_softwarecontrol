import json
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_role
from app.core.redis import redis_client
from app.db.session import get_db
from app.models.server import Server
from app.models.user import UserRole
from app.schemas.server import ServerCreate, ServerOut, ServerUpdate

router = APIRouter(prefix="/servers", tags=["servers"])

write_access = require_role(UserRole.admin, UserRole.infra)
delete_access = require_role(UserRole.admin)


async def _get_server_or_404(server_id: uuid.UUID, db: AsyncSession) -> Server:
    result = await db.execute(select(Server).where(Server.id == server_id))
    server = result.scalar_one_or_none()
    if server is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Server not found")
    return server


async def _with_live_metrics(server: Server) -> dict:
    """Merges the ORM row with the latest cached snapshot (see metrics.py ingest)."""
    cached = await redis_client.get(f"server:latest:{server.id}")
    live = json.loads(cached) if cached else {}
    return {
        "id": server.id,
        "name": server.name,
        "hostname": server.hostname,
        "ip_address": server.ip_address,
        "os_type": server.os_type,
        "os_version": server.os_version,
        "status": server.status,
        "is_active": server.is_active,
        "created_at": server.created_at,
        "updated_at": server.updated_at,
        "ram_total_gb": server.ram_total_gb,
        "disk_total_gb": server.disk_total_gb,

        # Live metrics
        "cpu_percent": live.get("cpu_percent"),
        "ram_percent": live.get("ram_percent"),
        "disk_percent": live.get("disk_percent"),
        "uptime_seconds": live.get("uptime_seconds"),
        "network_rx_bytes_sec": live.get("network_rx_bytes_sec"),
        "network_tx_bytes_sec": live.get("network_tx_bytes_sec"),
    }


@router.get("", response_model=list[ServerOut], dependencies=[Depends(get_current_user)])
async def list_servers(db: AsyncSession = Depends(get_db)) -> list[dict]:
    result = await db.execute(select(Server).order_by(Server.name))
    servers = result.scalars().all()
    return [await _with_live_metrics(server) for server in servers]


@router.get(
    "/{server_id}", response_model=ServerOut, dependencies=[Depends(get_current_user)]
)
async def get_server(server_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> dict:
    server = await _get_server_or_404(server_id, db)
    return await _with_live_metrics(server)


@router.post(
    "",
    response_model=ServerOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(write_access)],
)
async def create_server(payload: ServerCreate, db: AsyncSession = Depends(get_db)) -> Server:
    server = Server(
        name=payload.name,
        hostname=payload.hostname,
        ip_address=str(payload.ip_address),
        os_type=payload.os_type,
        os_version=payload.os_version,
    )
    db.add(server)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A server with this hostname or IP address already exists",
        ) from None
    await db.refresh(server)
    return server


@router.put(
    "/{server_id}", response_model=ServerOut, dependencies=[Depends(write_access)]
)
async def update_server(
    server_id: uuid.UUID, payload: ServerUpdate, db: AsyncSession = Depends(get_db)
) -> Server:
    server = await _get_server_or_404(server_id, db)

    updates = payload.model_dump(exclude_unset=True)
    if "ip_address" in updates and updates["ip_address"] is not None:
        updates["ip_address"] = str(updates["ip_address"])

    for field, value in updates.items():
        setattr(server, field, value)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A server with this hostname or IP address already exists",
        ) from None
    await db.refresh(server)
    return server


@router.delete(
    "/{server_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(delete_access)]
)
async def delete_server(server_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> None:
    server = await _get_server_or_404(server_id, db)
    await db.delete(server)
    await db.commit()
