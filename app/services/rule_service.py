from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.rule import Rule
from app.schemas.rule import RuleCreate, RuleUpdate
from app.services.model_updates import apply_changes


def list_rules(db: Session, tenant_id: int) -> list[Rule]:
    return list(db.scalars(select(Rule).where(Rule.tenant_id == tenant_id).order_by(Rule.priority.asc())))


def get_rule(db: Session, tenant_id: int, rule_id: int) -> Rule | None:
    return db.scalar(select(Rule).where(Rule.id == rule_id, Rule.tenant_id == tenant_id))


def create_rule(db: Session, tenant_id: int, payload: RuleCreate) -> Rule:
    rule = Rule(tenant_id=tenant_id, **payload.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


def update_rule(db: Session, rule: Rule, payload: RuleUpdate) -> Rule:
    apply_changes(rule, payload)
    db.commit()
    db.refresh(rule)
    return rule
