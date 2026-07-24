from datetime import datetime, timezone

from sqlalchemy import func, select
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


def run_job(db: Session, job: AutomationJob) -> AutomationJob:
    job.status = "completed"
    job.last_error = None
    job.next_run_at = None
    job.payload = {**(job.payload or {}), "last_run_at": datetime.now(timezone.utc).isoformat()}
    db.commit()
    db.refresh(job)
    return job


def retry_job(db: Session, job: AutomationJob) -> AutomationJob:
    if job.retry_count >= job.max_retries:
        job.status = "dead_letter"
        job.last_error = "Maximum retry count reached"
    else:
        job.retry_count += 1
        job.status = "queued"
        job.last_error = None
    db.commit()
    db.refresh(job)
    return job


def recover_job(db: Session, job: AutomationJob) -> AutomationJob:
    job.status = "queued"
    job.last_error = None
    db.commit()
    db.refresh(job)
    return job


def automation_monitoring(db: Session, tenant_id: int) -> dict[str, object]:
    total = db.scalar(select(func.count(AutomationJob.id)).where(AutomationJob.tenant_id == tenant_id)) or 0
    failed = db.scalar(
        select(func.count(AutomationJob.id)).where(AutomationJob.tenant_id == tenant_id, AutomationJob.status == "failed")
    ) or 0
    queued = db.scalar(
        select(func.count(AutomationJob.id)).where(AutomationJob.tenant_id == tenant_id, AutomationJob.status == "queued")
    ) or 0
    enabled = db.scalar(
        select(func.count(AutomationJob.id)).where(AutomationJob.tenant_id == tenant_id, AutomationJob.status == "enabled")
    ) or 0
    return {"total": total, "enabled": enabled, "queued": queued, "failed": failed}


def dead_letter_jobs(db: Session, tenant_id: int) -> list[AutomationJob]:
    return list(
        db.scalars(
            select(AutomationJob).where(
                AutomationJob.tenant_id == tenant_id,
                AutomationJob.status.in_(["dead_letter", "failed"]),
            )
        )
    )


def batch_run_jobs(db: Session, tenant_id: int) -> dict[str, object]:
    jobs = list(db.scalars(select(AutomationJob).where(AutomationJob.tenant_id == tenant_id, AutomationJob.status != "disabled")))
    for job in jobs:
        job.status = "completed"
        job.last_error = None
        job.payload = {**(job.payload or {}), "last_batch_run_at": datetime.now(timezone.utc).isoformat()}
    db.commit()
    return {"processed": len(jobs)}
