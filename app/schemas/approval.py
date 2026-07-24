from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import JsonDict, JsonList, Timestamped


class ApprovalCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    workflow_id: int | None = None
    approval_matrix: JsonList = Field(default_factory=list)
    payload: JsonDict | None = None
    due_at: datetime | None = None


class ApprovalAction(BaseModel):
    action: Literal["approve", "reject", "reassign"]
    next_level: int | None = Field(default=None, ge=1)


class ApprovalDelegate(BaseModel):
    delegated_to_user_id: int = Field(ge=1)
    reason: str | None = Field(default=None, max_length=255)


class ApprovalRead(Timestamped):
    id: int
    tenant_id: int
    workflow_id: int | None = None
    requester_id: int
    title: str
    status: str
    current_level: int
    approval_matrix: JsonList
    payload: JsonDict | None = None
    due_at: datetime | None = None
    decided_at: datetime | None = None
