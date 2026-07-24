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


def _value_for_path(facts: dict[str, object], path: str) -> object:
    value: object = facts
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def evaluate_expression(expression: dict[str, object], facts: dict[str, object], audit: list[str] | None = None) -> bool:
    audit = audit if audit is not None else []
    if not expression:
        audit.append("empty expression matched")
        return True

    if "all" in expression:
        items = expression["all"]
        if not isinstance(items, list):
            audit.append("all operator requires a list")
            return False
        return all(evaluate_expression(item, facts, audit) for item in items if isinstance(item, dict))

    if "any" in expression:
        items = expression["any"]
        if not isinstance(items, list):
            audit.append("any operator requires a list")
            return False
        return any(evaluate_expression(item, facts, audit) for item in items if isinstance(item, dict))

    field = expression.get("field")
    operator = expression.get("operator")
    expected = expression.get("value")
    if not isinstance(field, str) or not isinstance(operator, str):
        audit.append("condition requires field and operator")
        return False

    actual = _value_for_path(facts, field)
    matched = False
    try:
        if operator == "eq":
            matched = actual == expected
        elif operator == "ne":
            matched = actual != expected
        elif operator == "gt":
            matched = actual is not None and actual > expected
        elif operator == "gte":
            matched = actual is not None and actual >= expected
        elif operator == "lt":
            matched = actual is not None and actual < expected
        elif operator == "lte":
            matched = actual is not None and actual <= expected
        elif operator == "in":
            matched = isinstance(expected, list) and actual in expected
        elif operator == "contains":
            matched = isinstance(actual, (str, list)) and expected in actual
        else:
            audit.append(f"unsupported operator: {operator}")
            return False
    except TypeError:
        audit.append(f"{field} {operator} failed because values are not comparable")
        return False

    audit.append(f"{field} {operator} {expected!r} -> {matched}")
    return matched


def test_rule(rule: Rule, facts: dict[str, object]) -> dict[str, object]:
    audit: list[str] = []
    matched = evaluate_expression(rule.expression or {}, facts, audit)
    return {"matched": matched, "expression": rule.expression or {}, "facts": facts, "audit": audit}


def execute_rules(db: Session, tenant_id: int, facts: dict[str, object]) -> dict[str, object]:
    rows = list_rules(db, tenant_id)
    results = [{"rule_id": rule.id, "name": rule.name, **test_rule(rule, facts)} for rule in rows if rule.status != "disabled"]
    return {"matched_rules": [item for item in results if item["matched"]], "results": results}
