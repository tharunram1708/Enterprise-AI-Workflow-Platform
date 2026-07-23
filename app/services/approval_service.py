from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.approval import ApprovalRequest
from app.models.user import User
from app.schemas.approval import ApprovalAction, ApprovalCreate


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
