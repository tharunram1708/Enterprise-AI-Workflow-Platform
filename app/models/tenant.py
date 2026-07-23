from typing import Any

from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class Tenant(TimestampMixin, Base):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    status: Mapped[str] = mapped_column(String(32), default="active")
    billing_plan: Mapped[str] = mapped_column(String(80), default="starter")
    config: Mapped[dict[str, Any] | None] = mapped_column(JSON, default=dict)
    branding: Mapped[dict[str, Any] | None] = mapped_column(JSON, default=dict)
    limits: Mapped[dict[str, Any] | None] = mapped_column(JSON, default=dict)

    users = relationship("User", back_populates="tenant")
