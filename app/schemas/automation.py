from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import JsonDict, Timestamped


class AutomationJobCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    trigger_type: str = Field(min_length=2, max_length=40)
    workflow_id: int | None = None
    schedule: str | None = Field(default=None, max_length=120)
    max_retries: int = Field(default=3, ge=0, le=20)
    payload: JsonDict | None = None
    next_run_at: datetime | None = None


class AutomationJobUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=160)
    status: str | None = Field(default=None, max_length=32)
    schedule: str | None = Field(default=None, max_length=120)
    max_retries: int | None = Field(default=None, ge=0, le=20)
    payload: JsonDict | None = None
    next_run_at: datetime | None = None


class AutomationJobRead(Timestamped):
    id: int
    tenant_id: int
    workflow_id: int | None = None
    name: str
    trigger_type: str
    status: str
    schedule: str | None = None
    retry_count: int
    max_retries: int
    payload: JsonDict | None = None
    last_error: str | None = None
    next_run_at: datetime | None = None
