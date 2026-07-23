from sqlalchemy.orm import Session

from app.models.tenant import Tenant
from app.models.user import User
from app.schemas.tenant import TenantUpdate
from app.services.model_updates import apply_changes


def get_tenant_for_user(db: Session, user: User) -> Tenant:
    return db.get(Tenant, user.tenant_id)


def update_tenant(db: Session, tenant: Tenant, payload: TenantUpdate) -> Tenant:
    apply_changes(tenant, payload)
    db.commit()
    db.refresh(tenant)
    return tenant
