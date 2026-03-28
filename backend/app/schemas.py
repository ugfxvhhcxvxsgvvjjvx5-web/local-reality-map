"""
Pydantic 数据模型
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class NodeKind(str, Enum):
    project = "project"
    tool = "tool"
    script = "script"
    material = "material"
    entry = "entry"
    config = "config"


class NodeStatus(str, Enum):
    active = "active"
    idle = "idle"
    frozen = "frozen"
    archived = "archived"
    broken = "broken"
    unknown = "unknown"


class NodeBase(BaseModel):
    name: str
    kind: NodeKind
    path: Optional[str] = ""
    status: NodeStatus = NodeStatus.unknown
    runnable: bool = False
    run_cmd: Optional[str] = ""
    description: Optional[str] = ""
    tags: list[str] = Field(default_factory=list)
    links: list[str] = Field(default_factory=list)
    last_active: Optional[str] = ""
    notes: Optional[str] = ""


class NodeCreate(NodeBase):
    """新建节点"""
    pass


class NodeUpdate(BaseModel):
    """更新节点（所有字段可选）"""
    name: Optional[str] = None
    kind: Optional[NodeKind] = None
    path: Optional[str] = None
    status: Optional[NodeStatus] = None
    runnable: Optional[bool] = None
    run_cmd: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[list[str]] = None
    links: Optional[list[str]] = None
    last_active: Optional[str] = None
    notes: Optional[str] = None


class NodeResponse(NodeBase):
    id: str
    source: str = "manual"
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class StatsResponse(BaseModel):
    total: int
    by_status: dict[str, int]
    by_kind: dict[str, int]
