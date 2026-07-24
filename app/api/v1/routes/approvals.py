from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.approval import ApprovalAction, ApprovalCreate, ApprovalDelegate, ApprovalRead
from app.services.approval_service import (
    act_on_approval,
    approval_history,
    create_approval,
    delegate_approval,
    escalate_approval,
    get_approval,
    list_approvals,
)

router = APIRouter()


@router.get("", response_model=list[ApprovalRead])
def index(db: DbSession, current_user: CurrentUser) -> list[ApprovalRead]:
    return list_approvals(db, current_user.tenant_id)


@router.post("", response_model=ApprovalRead, status_code=status.HTTP_201_CREATED)
def create(payload: ApprovalCreate, db: DbSession, current_user: CurrentUser) -> ApprovalRead:
    return create_approval(db, current_user, payload)


@router.post("/{approval_id}/actions", response_model=ApprovalRead)
def action(
    approval_id: int,
    payload: ApprovalAction,
    db: DbSession,
    current_user: CurrentUser,
) -> ApprovalRead:
    approval = get_approval(db, current_user.tenant_id, approval_id)
    if approval is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found")
    return act_on_approval(db, approval, payload)


@router.get("/{approval_id}/history")
def history(approval_id: int, db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    approval = get_approval(db, current_user.tenant_id, approval_id)
    if approval is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found")
    return approval_history(approval)


@router.post("/{approval_id}/escalate")
def escalate(approval_id: int, db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    approval = get_approval(db, current_user.tenant_id, approval_id)
    if approval is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found")
    return escalate_approval(db, approval)


@router.post("/{approval_id}/delegate")
def delegate(
    approval_id: int,
    payload: ApprovalDelegate,
    db: DbSession,
    current_user: CurrentUser,
) -> dict[str, object]:
    approval = get_approval(db, current_user.tenant_id, approval_id)
    if approval is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found")
    return delegate_approval(db, approval, payload)
