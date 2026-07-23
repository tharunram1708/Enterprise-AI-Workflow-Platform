from fastapi import APIRouter

from app.api.dependencies import AdminUser, DbSession
from app.schemas.tenant import TenantRead, TenantUpdate
from app.services.tenant_service import get_tenant_for_user, update_tenant

router = APIRouter()


@router.get("/current", response_model=TenantRead)
def current_tenant(db: DbSession, current_user: AdminUser) -> TenantRead:
    return get_tenant_for_user(db, current_user)


@router.patch("/current", response_model=TenantRead)
def update_current_tenant(payload: TenantUpdate, db: DbSession, current_user: AdminUser) -> TenantRead:
    tenant = get_tenant_for_user(db, current_user)
    return update_tenant(db, tenant, payload)
