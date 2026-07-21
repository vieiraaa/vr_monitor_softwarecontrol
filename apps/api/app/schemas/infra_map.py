import uuid

from pydantic import BaseModel, ConfigDict

from app.models.infra_map import NodeType
from app.models.server import ServerStatus


class InfraMapNodeBase(BaseModel):
    parent_id: uuid.UUID | None = None
    server_id: uuid.UUID | None = None
    type: NodeType
    name: str
    position_x: float | None = None
    position_y: float | None = None


class InfraMapNodeCreate(InfraMapNodeBase):
    status: ServerStatus = ServerStatus.unknown


class InfraMapNodeUpdate(BaseModel):
    parent_id: uuid.UUID | None = None
    name: str | None = None
    status: ServerStatus | None = None
    position_x: float | None = None
    position_y: float | None = None


class InfraMapNodeOut(InfraMapNodeBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: ServerStatus
