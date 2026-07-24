from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.automation import AutomationJobCreate, AutomationJobRead, AutomationJobUpdate
from app.services.automation_service import (
    automation_monitoring,
    batch_run_jobs,
    create_job,
    dead_letter_jobs,
    get_job,
    list_jobs,
    recover_job,
    retry_job,
    run_job,
    update_job,
)

router = APIRouter()


@router.get("", response_model=list[AutomationJobRead])
def index(db: DbSession, current_user: CurrentUser) -> list[AutomationJobRead]:
    return list_jobs(db, current_user.tenant_id)


@router.post("", response_model=AutomationJobRead, status_code=status.HTTP_201_CREATED)
def create(payload: AutomationJobCreate, db: DbSession, current_user: CurrentUser) -> AutomationJobRead:
    return create_job(db, current_user.tenant_id, payload)


@router.get("/monitoring")
def monitoring(db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    return automation_monitoring(db, current_user.tenant_id)


@router.get("/queue")
def queue(db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    stats = automation_monitoring(db, current_user.tenant_id)
    return {"queue_backend": "synchronous-phase-1", **stats}


@router.get("/dead-letter", response_model=list[AutomationJobRead])
def dead_letter(db: DbSession, current_user: CurrentUser) -> list[AutomationJobRead]:
    return dead_letter_jobs(db, current_user.tenant_id)


@router.post("/batch-run")
def batch_run(db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    return batch_run_jobs(db, current_user.tenant_id)


@router.patch("/{job_id}", response_model=AutomationJobRead)
def update(job_id: int, payload: AutomationJobUpdate, db: DbSession, current_user: CurrentUser) -> AutomationJobRead:
    job = get_job(db, current_user.tenant_id, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Automation job not found")
    return update_job(db, job, payload)


@router.post("/{job_id}/run", response_model=AutomationJobRead)
def run(job_id: int, db: DbSession, current_user: CurrentUser) -> AutomationJobRead:
    job = get_job(db, current_user.tenant_id, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Automation job not found")
    return run_job(db, job)


@router.post("/{job_id}/retry", response_model=AutomationJobRead)
def retry(job_id: int, db: DbSession, current_user: CurrentUser) -> AutomationJobRead:
    job = get_job(db, current_user.tenant_id, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Automation job not found")
    return retry_job(db, job)


@router.post("/{job_id}/recover", response_model=AutomationJobRead)
def recover(job_id: int, db: DbSession, current_user: CurrentUser) -> AutomationJobRead:
    job = get_job(db, current_user.tenant_id, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Automation job not found")
    return recover_job(db, job)
