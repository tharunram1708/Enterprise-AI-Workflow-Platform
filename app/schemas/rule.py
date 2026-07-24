from pydantic import BaseModel, Field

from app.schemas.common import JsonDict, Timestamped


class RuleCreate(BaseModel):
    category: str = Field(min_length=2, max_length=80)
    name: str = Field(min_length=2, max_length=160)
    priority: int = Field(default=100, ge=1)
    expression: JsonDict = Field(default_factory=dict)


class RuleUpdate(BaseModel):
    category: str | None = Field(default=None, max_length=80)
    name: str | None = Field(default=None, max_length=160)
    status: str | None = Field(default=None, max_length=32)
    priority: int | None = Field(default=None, ge=1)
    expression: JsonDict | None = None


class RuleTestRequest(BaseModel):
    facts: JsonDict = Field(default_factory=dict)


class RuleExecutionRead(BaseModel):
    matched: bool
    expression: JsonDict
    facts: JsonDict
    audit: list[str]


class RuleRead(Timestamped):
    id: int
    tenant_id: int
    category: str
    name: str
    status: str
    version: int
    priority: int
    expression: JsonDict
