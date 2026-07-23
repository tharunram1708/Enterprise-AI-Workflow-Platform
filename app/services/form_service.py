from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.form import FormDefinition
from app.schemas.form import FormCreate, FormUpdate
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
