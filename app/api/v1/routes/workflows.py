from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.workflow import WorkflowCreate, WorkflowExecuteRequest, WorkflowRead, WorkflowRunRead, WorkflowUpdate
from app.services.workflow_service import (
    create_workflow,
    execute_workflow,
    get_workflow,
    list_workflow_runs,
    list_workflows,
    publish_workflow,
    rollback_workflow,
    update_workflow,
    validate_workflow,
    workflow_templates,
)

router = APIRouter()


@router.get("", response_model=list[WorkflowRead])
def index(db: DbSession, current_user: CurrentUser) -> list[WorkflowRead]:
    return list_workflows(db, current_user.tenant_id)


@router.post("", response_model=WorkflowRead, status_code=status.HTTP_201_CREATED)
def create(payload: WorkflowCreate, db: DbSession, current_user: CurrentUser) -> WorkflowRead:
    return create_workflow(db, current_user.tenant_id, payload)


@router.get("/templates")
def templates(_: CurrentUser) -> dict[str, object]:
    return {"items": workflow_templates()}


@router.get("/{workflow_id}", response_model=WorkflowRead)
def show(workflow_id: int, db: DbSession, current_user: CurrentUser) -> WorkflowRead:
    workflow = get_workflow(db, current_user.tenant_id, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return workflow


@router.patch("/{workflow_id}", response_model=WorkflowRead)
def update(
    workflow_id: int,
    payload: WorkflowUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> WorkflowRead:
    workflow = get_workflow(db, current_user.tenant_id, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return update_workflow(db, workflow, payload)


@router.post("/{workflow_id}/publish", response_model=WorkflowRead)
def publish(workflow_id: int, db: DbSession, current_user: CurrentUser) -> WorkflowRead:
    workflow = get_workflow(db, current_user.tenant_id, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return publish_workflow(db, workflow)


@router.post("/{workflow_id}/validate")
def validate(workflow_id: int, db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    workflow = get_workflow(db, current_user.tenant_id, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return validate_workflow(workflow)


@router.post("/{workflow_id}/execute", response_model=WorkflowRunRead)
def execute(
    workflow_id: int,
    payload: WorkflowExecuteRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> WorkflowRunRead:
    workflow = get_workflow(db, current_user.tenant_id, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return execute_workflow(db, workflow, payload)


@router.get("/{workflow_id}/runs", response_model=list[WorkflowRunRead])
def runs(workflow_id: int, db: DbSession, current_user: CurrentUser) -> list[WorkflowRunRead]:
    workflow = get_workflow(db, current_user.tenant_id, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return list_workflow_runs(db, current_user.tenant_id, workflow_id)


@router.post("/{workflow_id}/rollback", response_model=WorkflowRead)
def rollback(
    workflow_id: int,
    source_version: int,
    db: DbSession,
    current_user: CurrentUser,
) -> WorkflowRead:
    workflow = get_workflow(db, current_user.tenant_id, workflow_id)
    if workflow is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    rolled_back = rollback_workflow(db, current_user.tenant_id, workflow, source_version)
    if rolled_back is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow version not found")
    return rolled_back
