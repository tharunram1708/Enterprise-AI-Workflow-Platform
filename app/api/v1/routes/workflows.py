from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.workflow import WorkflowCreate, WorkflowRead, WorkflowUpdate
from app.services.workflow_service import create_workflow, get_workflow, list_workflows, publish_workflow, update_workflow

router = APIRouter()


@router.get("", response_model=list[WorkflowRead])
def index(db: DbSession, current_user: CurrentUser) -> list[WorkflowRead]:
    return list_workflows(db, current_user.tenant_id)


@router.post("", response_model=WorkflowRead, status_code=status.HTTP_201_CREATED)
def create(payload: WorkflowCreate, db: DbSession, current_user: CurrentUser) -> WorkflowRead:
    return create_workflow(db, current_user.tenant_id, payload)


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
