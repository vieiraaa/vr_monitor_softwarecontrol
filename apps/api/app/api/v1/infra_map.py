import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_role
from app.core.redis import redis_client
from app.db.session import get_db
from app.models.alert import AlertHistory, AlertStatus
from app.models.infra_map import InfraMapNode
from app.models.server import ServerStatus
from app.models.user import UserRole
from app.schemas.infra_map import InfraMapNodeCreate, InfraMapNodeOut, InfraMapNodeUpdate

router = APIRouter(prefix="/infra-map", tags=["infra-map"])

write_access = require_role(UserRole.admin, UserRole.infra)
delete_access = require_role(UserRole.admin)


async def _get_node_or_404(node_id: uuid.UUID, db: AsyncSession) -> InfraMapNode:
    result = await db.execute(select(InfraMapNode).where(InfraMapNode.id == node_id))
    node = result.scalar_one_or_none()
    if node is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Node not found")
    return node


async def _live_status(db: AsyncSession, node: InfraMapNode) -> ServerStatus:
    """Nodes without a linked server use their manually-set status (e.g. a firewall
    with no exporter). Nodes linked to a server get their color computed live:
    no recent metrics -> offline; recent metrics + an open alert -> warning;
    otherwise -> online."""
    if node.server_id is None:
        return node.status

    cached = await redis_client.get(f"server:latest:{node.server_id}")
    if cached is None:
        return ServerStatus.offline

    result = await db.execute(
        select(AlertHistory.id).where(
            AlertHistory.server_id == node.server_id, AlertHistory.status == AlertStatus.open
        )
    )
    return ServerStatus.warning if result.first() is not None else ServerStatus.online


@router.get("", response_model=list[InfraMapNodeOut], dependencies=[Depends(get_current_user)])
async def list_nodes(db: AsyncSession = Depends(get_db)) -> list[dict]:
    result = await db.execute(select(InfraMapNode))
    nodes = result.scalars().all()

    return [
        {
            "id": node.id,
            "parent_id": node.parent_id,
            "server_id": node.server_id,
            "type": node.type,
            "name": node.name,
            "status": await _live_status(db, node),
            "position_x": node.position_x,
            "position_y": node.position_y,
        }
        for node in nodes
    ]


@router.post(
    "",
    response_model=InfraMapNodeOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(write_access)],
)
async def create_node(payload: InfraMapNodeCreate, db: AsyncSession = Depends(get_db)) -> InfraMapNode:
    node = InfraMapNode(**payload.model_dump())
    db.add(node)
    await db.commit()
    await db.refresh(node)
    return node


@router.put("/{node_id}", response_model=InfraMapNodeOut, dependencies=[Depends(write_access)])
async def update_node(
    node_id: uuid.UUID, payload: InfraMapNodeUpdate, db: AsyncSession = Depends(get_db)
) -> InfraMapNode:
    node = await _get_node_or_404(node_id, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(node, field, value)
    await db.commit()
    await db.refresh(node)
    return node


@router.delete(
    "/{node_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(delete_access)]
)
async def delete_node(node_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> None:
    node = await _get_node_or_404(node_id, db)
    await db.delete(node)
    await db.commit()
