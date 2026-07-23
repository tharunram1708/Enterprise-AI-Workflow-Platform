from pydantic import BaseModel, Field

from app.schemas.common import JsonDict, Timestamped


class TenantRead(Timestamped):
    id: int
    name: str
    slug: str
    status: str
    billing_plan: str
    config: JsonDict | None = None
    branding: JsonDict | None = None
    limits: JsonDict | None = None


class TenantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    billing_plan: str | None = Field(default=None, max_length=80)
    config: JsonDict | None = None
    branding: JsonDict | None = None
    limits: JsonDict | None = None
