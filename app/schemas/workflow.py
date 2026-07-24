from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import JsonDict, Timestamped


class WorkflowCreate(BaseModel):
    key: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=2, max_length=160)
    description: str | None = None
    definition: JsonDict = Field(default_factory=dict)


class WorkflowUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = None
    status: str | None = Field(default=None, max_length=32)
    definition: JsonDict | None = None


class WorkflowExecuteRequest(BaseModel):
    input_payload: JsonDict = Field(default_factory=dict)


class WorkflowRunRead(Timestamped):
    id: int
    tenant_id: int
    workflow_id: int
    status: str
    input_payload: JsonDict | None = None
    output_payload: JsonDict | None = None
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class WorkflowRead(Timestamped):
    id: int
    tenant_id: int
    key: str
    name: str
    description: str | None = None
    status: str
    version: int
    definition: JsonDict
    is_published: bool
    published_at: datetime | None = None
