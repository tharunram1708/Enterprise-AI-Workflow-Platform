from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.approval import ApprovalRequest
from app.models.user import User
from app.schemas.approval import ApprovalAction, ApprovalCreate, ApprovalDelegate


def list_approvals(db: Session, tenant_id: int) -> list[ApprovalRequest]:
    return list(db.scalars(select(ApprovalRequest).where(ApprovalRequest.tenant_id == tenant_id)))


def get_approval(db: Session, tenant_id: int, approval_id: int) -> ApprovalRequest | None:
    return db.scalar(select(ApprovalRequest).where(ApprovalRequest.id == approval_id, ApprovalRequest.tenant_id == tenant_id))


def create_approval(db: Session, user: User, payload: ApprovalCreate) -> ApprovalRequest:
    approval = ApprovalRequest(tenant_id=user.tenant_id, requester_id=user.id, **payload.model_dump())
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


def act_on_approval(db: Session, approval: ApprovalRequest, payload: ApprovalAction) -> ApprovalRequest:
    if payload.action == "approve":
        approval.status = "approved"
        approval.decided_at = datetime.now(timezone.utc)
    elif payload.action == "reject":
        approval.status = "rejected"
        approval.decided_at = datetime.now(timezone.utc)
    else:
        approval.status = "pending"
        approval.current_level = payload.next_level or approval.current_level

    db.commit()
    db.refresh(approval)
    return approval


def approval_history(approval: ApprovalRequest) -> dict[str, object]:
    return {
        "approval_id": approval.id,
        "status": approval.status,
        "current_level": approval.current_level,
        "requester_id": approval.requester_id,
        "created_at": approval.created_at,
        "updated_at": approval.updated_at,
        "decided_at": approval.decided_at,
        "sla": {
            "due_at": approval.due_at,
            "breached": approval.due_at is not None and approval.status == "pending" and approval.due_at < datetime.now(timezone.utc),
        },
        "matrix": approval.approval_matrix,
    }


def escalate_approval(db: Session, approval: ApprovalRequest) -> dict[str, object]:
    approval.current_level += 1
    approval.status = "escalated"
    db.commit()
    db.refresh(approval)
    return {
        "approval": approval,
        "notification": {
            "type": "approval_escalated",
            "approval_id": approval.id,
            "level": approval.current_level,
        },
    }


def delegate_approval(db: Session, approval: ApprovalRequest, payload: ApprovalDelegate) -> dict[str, object]:
    approval.status = "delegated"
    approval.payload = {
        **(approval.payload or {}),
        "delegation": {
            "delegated_to_user_id": payload.delegated_to_user_id,
            "reason": payload.reason,
            "delegated_at": datetime.now(timezone.utc).isoformat(),
        },
    }
    db.commit()
    db.refresh(approval)
    return {
        "approval": approval,
        "notification": {
            "type": "approval_delegated",
            "approval_id": approval.id,
            "delegated_to_user_id": payload.delegated_to_user_id,
        },
    }
