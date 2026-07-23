from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.form import FormCreate, FormRead, FormUpdate
from app.services.form_service import create_form, get_form, list_forms, update_form

router = APIRouter()


@router.get("", response_model=list[FormRead])
def index(db: DbSession, current_user: CurrentUser) -> list[FormRead]:
    return list_forms(db, current_user.tenant_id)


@router.post("", response_model=FormRead, status_code=status.HTTP_201_CREATED)
def create(payload: FormCreate, db: DbSession, current_user: CurrentUser) -> FormRead:
    return create_form(db, current_user.tenant_id, payload)


@router.patch("/{form_id}", response_model=FormRead)
def update(form_id: int, payload: FormUpdate, db: DbSession, current_user: CurrentUser) -> FormRead:
    form = get_form(db, current_user.tenant_id, form_id)
    if form is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Form not found")
    return update_form(db, form, payload)
