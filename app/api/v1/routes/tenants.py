from fastapi import APIRouter
from sqlalchemy import func, select

from app.api.dependencies import AdminUser, DbSession
from app.models.approval import ApprovalRequest
from app.models.automation import AutomationJob
from app.models.form import FormDefinition
from app.models.rule import Rule
from app.schemas.tenant import TenantRead, TenantUpdate
from app.models.workflow import Workflow, WorkflowRun
from app.services.tenant_service import get_tenant_for_user, update_tenant

router = APIRouter()


@router.get("/current", response_model=TenantRead)
def current_tenant(db: DbSession, current_user: AdminUser) -> TenantRead:
    return get_tenant_for_user(db, current_user)


@router.patch("/current", response_model=TenantRead)
def update_current_tenant(payload: TenantUpdate, db: DbSession, current_user: AdminUser) -> TenantRead:
    tenant = get_tenant_for_user(db, current_user)
    return update_tenant(db, tenant, payload)


@router.get("/current/analytics")
def tenant_analytics(db: DbSession, current_user: AdminUser) -> dict[str, object]:
    tenant_id = current_user.tenant_id
    return {
        "tenant_id": tenant_id,
        "workflows": db.scalar(select(func.count(Workflow.id)).where(Workflow.tenant_id == tenant_id)) or 0,
        "workflow_runs": db.scalar(select(func.count(WorkflowRun.id)).where(WorkflowRun.tenant_id == tenant_id)) or 0,
        "rules": db.scalar(select(func.count(Rule.id)).where(Rule.tenant_id == tenant_id)) or 0,
        "forms": db.scalar(select(func.count(FormDefinition.id)).where(FormDefinition.tenant_id == tenant_id)) or 0,
        "approvals": db.scalar(select(func.count(ApprovalRequest.id)).where(ApprovalRequest.tenant_id == tenant_id)) or 0,
        "automation_jobs": db.scalar(select(func.count(AutomationJob.id)).where(AutomationJob.tenant_id == tenant_id)) or 0,
    }


@router.get("/current/monitoring")
def tenant_monitoring(db: DbSession, current_user: AdminUser) -> dict[str, object]:
    tenant_id = current_user.tenant_id
    failed_jobs = db.scalar(
        select(func.count(AutomationJob.id)).where(AutomationJob.tenant_id == tenant_id, AutomationJob.status == "failed")
    ) or 0
    pending_approvals = db.scalar(
        select(func.count(ApprovalRequest.id)).where(
            ApprovalRequest.tenant_id == tenant_id,
            ApprovalRequest.status == "pending",
        )
    ) or 0
    return {
        "tenant_id": tenant_id,
        "status": "attention_required" if failed_jobs or pending_approvals else "healthy",
        "failed_jobs": failed_jobs,
        "pending_approvals": pending_approvals,
    }


@router.get("/current/backup")
def tenant_backup(db: DbSession, current_user: AdminUser) -> dict[str, object]:
    tenant = get_tenant_for_user(db, current_user)
    return {
        "tenant": TenantRead.model_validate(tenant).model_dump(mode="json"),
        "analytics": tenant_analytics(db, current_user),
        "backup_type": "metadata-export",
    }
