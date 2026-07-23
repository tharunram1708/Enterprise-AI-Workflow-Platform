from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.automation import AutomationJobCreate, AutomationJobRead, AutomationJobUpdate
from app.services.automation_service import create_job, get_job, list_jobs, update_job

router = APIRouter()


@router.get("", response_model=list[AutomationJobRead])
def index(db: DbSession, current_user: CurrentUser) -> list[AutomationJobRead]:
    return list_jobs(db, current_user.tenant_id)


@router.post("", response_model=AutomationJobRead, status_code=status.HTTP_201_CREATED)
def create(payload: AutomationJobCreate, db: DbSession, current_user: CurrentUser) -> AutomationJobRead:
    return create_job(db, current_user.tenant_id, payload)


@router.patch("/{job_id}", response_model=AutomationJobRead)
def update(job_id: int, payload: AutomationJobUpdate, db: DbSession, current_user: CurrentUser) -> AutomationJobRead:
    job = get_job(db, current_user.tenant_id, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Automation job not found")
    return update_job(db, job, payload)
