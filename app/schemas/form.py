from pydantic import BaseModel, Field

from app.schemas.common import JsonDict, JsonList, Timestamped


class FormCreate(BaseModel):
    key: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=2, max_length=160)
    sections: JsonList = Field(default_factory=list)
    fields: JsonList = Field(default_factory=list)


class FormUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=160)
    status: str | None = Field(default=None, max_length=32)
    sections: JsonList | None = None
    fields: JsonList | None = None


class FormSubmissionRequest(BaseModel):
    data: JsonDict = Field(default_factory=dict)
    attachments: JsonList = Field(default_factory=list)


class FormRead(Timestamped):
    id: int
    tenant_id: int
    key: str
    name: str
    status: str
    version: int
    sections: JsonList
    fields: JsonList
