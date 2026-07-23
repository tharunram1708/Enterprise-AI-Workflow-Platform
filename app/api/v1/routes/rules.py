from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.rule import RuleCreate, RuleRead, RuleUpdate
from app.services.rule_service import create_rule, get_rule, list_rules, update_rule

router = APIRouter()


@router.get("", response_model=list[RuleRead])
def index(db: DbSession, current_user: CurrentUser) -> list[RuleRead]:
    return list_rules(db, current_user.tenant_id)


@router.post("", response_model=RuleRead, status_code=status.HTTP_201_CREATED)
def create(payload: RuleCreate, db: DbSession, current_user: CurrentUser) -> RuleRead:
    return create_rule(db, current_user.tenant_id, payload)


@router.patch("/{rule_id}", response_model=RuleRead)
def update(rule_id: int, payload: RuleUpdate, db: DbSession, current_user: CurrentUser) -> RuleRead:
    rule = get_rule(db, current_user.tenant_id, rule_id)
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")
    return update_rule(db, rule, payload)
