from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.form import FormDefinition
from app.schemas.form import FormCreate, FormSubmissionRequest, FormUpdate
from app.services.model_updates import apply_changes


def list_forms(db: Session, tenant_id: int) -> list[FormDefinition]:
    return list(db.scalars(select(FormDefinition).where(FormDefinition.tenant_id == tenant_id)))


def get_form(db: Session, tenant_id: int, form_id: int) -> FormDefinition | None:
    return db.scalar(select(FormDefinition).where(FormDefinition.id == form_id, FormDefinition.tenant_id == tenant_id))


def create_form(db: Session, tenant_id: int, payload: FormCreate) -> FormDefinition:
    form = FormDefinition(tenant_id=tenant_id, **payload.model_dump())
    db.add(form)
    db.commit()
    db.refresh(form)
    return form


def update_form(db: Session, form: FormDefinition, payload: FormUpdate) -> FormDefinition:
    apply_changes(form, payload)
    db.commit()
    db.refresh(form)
    return form


def form_templates() -> list[dict[str, object]]:
    return [
        {
            "key": "employee-onboarding",
            "name": "Employee Onboarding",
            "sections": [{"key": "employee", "title": "Employee"}],
            "fields": [{"key": "full_name", "type": "text", "required": True}],
        },
        {
            "key": "purchase-request",
            "name": "Purchase Request",
            "sections": [{"key": "request", "title": "Request"}],
            "fields": [{"key": "amount", "type": "number", "required": True}],
        },
    ]


def save_draft(db: Session, form: FormDefinition, payload: FormUpdate) -> FormDefinition:
    apply_changes(form, payload)
    form.status = "draft"
    db.commit()
    db.refresh(form)
    return form


def validate_submission(form: FormDefinition, payload: FormSubmissionRequest) -> dict[str, object]:
    errors: list[str] = []
    field_count = 0
    required_count = 0

    for field in form.fields or []:
        if not isinstance(field, dict):
            continue
        field_count += 1
        key = field.get("key") or field.get("name")
        required = bool(field.get("required"))
        if required:
            required_count += 1
        if required and key not in payload.data:
            errors.append(f"{key} is required")
        if field.get("type") == "number" and key in payload.data and not isinstance(payload.data[key], (int, float)):
            errors.append(f"{key} must be a number")
        if field.get("type") == "attachment" and key in payload.data and not payload.attachments:
            errors.append(f"{key} requires an attachment")

    return {
        "valid": not errors,
        "errors": errors,
        "field_count": field_count,
        "required_field_count": required_count,
        "attachment_count": len(payload.attachments),
    }


def form_analytics(form: FormDefinition) -> dict[str, object]:
    fields = [field for field in (form.fields or []) if isinstance(field, dict)]
    required = [field for field in fields if field.get("required")]
    conditional = [field for field in fields if field.get("visible_when") or field.get("conditional")]
    attachments = [field for field in fields if field.get("type") == "attachment"]
    return {
        "form_id": form.id,
        "sections": len(form.sections or []),
        "fields": len(fields),
        "required_fields": len(required),
        "conditional_fields": len(conditional),
        "attachment_fields": len(attachments),
        "status": form.status,
        "version": form.version,
    }
