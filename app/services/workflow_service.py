from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.workflow import Workflow
from app.schemas.workflow import WorkflowCreate, WorkflowUpdate
from app.services.model_updates import apply_changes


def list_workflows(db: Session, tenant_id: int) -> list[Workflow]:
    return list(db.scalars(select(Workflow).where(Workflow.tenant_id == tenant_id).order_by(Workflow.created_at.desc())))


def get_workflow(db: Session, tenant_id: int, workflow_id: int) -> Workflow | None:
    return db.scalar(select(Workflow).where(Workflow.id == workflow_id, Workflow.tenant_id == tenant_id))


def create_workflow(db: Session, tenant_id: int, payload: WorkflowCreate) -> Workflow:
    workflow = Workflow(tenant_id=tenant_id, **payload.model_dump())
    db.add(workflow)
    db.commit()
    db.refresh(workflow)
    return workflow


def update_workflow(db: Session, workflow: Workflow, payload: WorkflowUpdate) -> Workflow:
    apply_changes(workflow, payload)
    db.commit()
    db.refresh(workflow)
    return workflow


def publish_workflow(db: Session, workflow: Workflow) -> Workflow:
    workflow.status = "published"
    workflow.is_published = True
    workflow.published_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(workflow)
    return workflow
