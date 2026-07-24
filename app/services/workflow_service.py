from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.workflow import Workflow, WorkflowRun
from app.schemas.workflow import WorkflowCreate, WorkflowExecuteRequest, WorkflowUpdate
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


def workflow_templates() -> list[dict[str, object]]:
    return [
        {
            "key": "approval-flow",
            "name": "Approval Flow",
            "definition": {
                "nodes": [{"id": "submit"}, {"id": "review"}, {"id": "complete"}],
                "edges": [{"from": "submit", "to": "review"}, {"from": "review", "to": "complete"}],
            },
        },
        {
            "key": "automation-flow",
            "name": "Automation Flow",
            "definition": {
                "nodes": [{"id": "trigger"}, {"id": "rule-check"}, {"id": "job"}],
                "edges": [{"from": "trigger", "to": "rule-check"}, {"from": "rule-check", "to": "job"}],
            },
        },
    ]


def validate_workflow(workflow: Workflow) -> dict[str, object]:
    definition = workflow.definition or {}
    nodes = definition.get("nodes", [])
    edges = definition.get("edges", [])
    errors: list[str] = []

    if not isinstance(nodes, list) or not nodes:
        errors.append("definition.nodes must contain at least one node")
    if not isinstance(edges, list):
        errors.append("definition.edges must be a list")

    node_ids = {node.get("id") for node in nodes if isinstance(node, dict)}
    for edge in edges if isinstance(edges, list) else []:
        if not isinstance(edge, dict):
            errors.append("each edge must be an object")
            continue
        if edge.get("from") not in node_ids or edge.get("to") not in node_ids:
            errors.append("each edge must reference existing node ids")

    return {"valid": not errors, "errors": errors}


def execute_workflow(db: Session, workflow: Workflow, payload: WorkflowExecuteRequest) -> WorkflowRun:
    started_at = datetime.now(timezone.utc)
    validation = validate_workflow(workflow)
    run = WorkflowRun(
        tenant_id=workflow.tenant_id,
        workflow_id=workflow.id,
        status="completed" if validation["valid"] else "failed",
        input_payload=payload.input_payload,
        output_payload={"workflow_key": workflow.key, "accepted": validation["valid"]},
        error_message="; ".join(validation["errors"]) if validation["errors"] else None,
        started_at=started_at,
        finished_at=datetime.now(timezone.utc),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def list_workflow_runs(db: Session, tenant_id: int, workflow_id: int) -> list[WorkflowRun]:
    return list(
        db.scalars(
            select(WorkflowRun)
            .where(WorkflowRun.tenant_id == tenant_id, WorkflowRun.workflow_id == workflow_id)
            .order_by(WorkflowRun.created_at.desc())
        )
    )


def rollback_workflow(db: Session, tenant_id: int, workflow: Workflow, source_version: int) -> Workflow | None:
    source = db.scalar(
        select(Workflow).where(
            Workflow.tenant_id == tenant_id,
            Workflow.key == workflow.key,
            Workflow.version == source_version,
        )
    )
    if source is None:
        return None

    latest_version = db.scalar(
        select(Workflow.version)
        .where(Workflow.tenant_id == tenant_id, Workflow.key == workflow.key)
        .order_by(Workflow.version.desc())
        .limit(1)
    ) or workflow.version
    rolled_back = Workflow(
        tenant_id=tenant_id,
        key=workflow.key,
        name=f"{source.name} rollback",
        description=source.description,
        status="draft",
        version=latest_version + 1,
        definition=source.definition,
    )
    db.add(rolled_back)
    db.commit()
    db.refresh(rolled_back)
    return rolled_back
