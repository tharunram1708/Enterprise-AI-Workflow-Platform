from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.automation import AutomationJob
from app.schemas.automation import AutomationJobCreate, AutomationJobUpdate
from app.services.model_updates import apply_changes


def list_jobs(db: Session, tenant_id: int) -> list[AutomationJob]:
    return list(db.scalars(select(AutomationJob).where(AutomationJob.tenant_id == tenant_id)))


def get_job(db: Session, tenant_id: int, job_id: int) -> AutomationJob | None:
    return db.scalar(select(AutomationJob).where(AutomationJob.id == job_id, AutomationJob.tenant_id == tenant_id))


def create_job(db: Session, tenant_id: int, payload: AutomationJobCreate) -> AutomationJob:
    job = AutomationJob(tenant_id=tenant_id, **payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def update_job(db: Session, job: AutomationJob, payload: AutomationJobUpdate) -> AutomationJob:
    apply_changes(job, payload)
    db.commit()
    db.refresh(job)
    return job
