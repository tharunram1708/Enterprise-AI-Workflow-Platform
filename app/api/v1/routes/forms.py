from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.form import FormCreate, FormRead, FormSubmissionRequest, FormUpdate
from app.services.form_service import (
    create_form,
    form_analytics,
    form_templates,
    get_form,
    list_forms,
    save_draft,
    update_form,
    validate_submission,
)

router = APIRouter()


@router.get("", response_model=list[FormRead])
def index(db: DbSession, current_user: CurrentUser) -> list[FormRead]:
    return list_forms(db, current_user.tenant_id)


@router.post("", response_model=FormRead, status_code=status.HTTP_201_CREATED)
def create(payload: FormCreate, db: DbSession, current_user: CurrentUser) -> FormRead:
    return create_form(db, current_user.tenant_id, payload)


@router.get("/templates")
def templates(_: CurrentUser) -> dict[str, object]:
    return {"items": form_templates()}


@router.patch("/{form_id}", response_model=FormRead)
def update(form_id: int, payload: FormUpdate, db: DbSession, current_user: CurrentUser) -> FormRead:
    form = get_form(db, current_user.tenant_id, form_id)
    if form is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Form not found")
    return update_form(db, form, payload)


@router.post("/{form_id}/draft", response_model=FormRead)
def draft(form_id: int, payload: FormUpdate, db: DbSession, current_user: CurrentUser) -> FormRead:
    form = get_form(db, current_user.tenant_id, form_id)
    if form is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Form not found")
    return save_draft(db, form, payload)


@router.post("/{form_id}/validate-submission")
def validate(form_id: int, payload: FormSubmissionRequest, db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    form = get_form(db, current_user.tenant_id, form_id)
    if form is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Form not found")
    return validate_submission(form, payload)


@router.get("/{form_id}/analytics")
def analytics(form_id: int, db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    form = get_form(db, current_user.tenant_id, form_id)
    if form is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Form not found")
    return form_analytics(form)
