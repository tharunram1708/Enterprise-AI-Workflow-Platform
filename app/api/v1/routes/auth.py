from fastapi import APIRouter, HTTPException, Request, status
from fastapi.params import Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.auth import LoginToken, RefreshTokenRequest, RegisterRequest, UserRead
from app.services.auth_service import (
    authenticate_user,
    create_login_tokens,
    refresh_login_tokens,
    register_owner,
    revoke_refresh_session,
)

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: DbSession) -> UserRead:
    return register_owner(db, payload)


@router.post("/login", response_model=LoginToken)
def login(
    request: Request,
    db: DbSession,
    form: OAuth2PasswordRequestForm = Depends(),
) -> LoginToken:
    user = authenticate_user(db, email=form.username, password=form.password)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    return create_login_tokens(
        db,
        user=user,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


@router.post("/refresh", response_model=LoginToken)
def refresh(payload: RefreshTokenRequest, db: DbSession) -> LoginToken:
    return refresh_login_tokens(db, payload.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshTokenRequest, db: DbSession) -> None:
    revoke_refresh_session(db, payload.refresh_token)


@router.get("/me", response_model=UserRead)
def me(current_user: CurrentUser) -> UserRead:
    return current_user
