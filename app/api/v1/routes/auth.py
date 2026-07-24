from fastapi import APIRouter, HTTPException, Request, status
from fastapi.params import Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import CurrentUser, DbSession
from app.core.config import settings
from app.models.session import AuthSession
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


@router.post("/mfa/enable", response_model=UserRead)
def enable_mfa(db: DbSession, current_user: CurrentUser) -> UserRead:
    current_user.mfa_enabled = True
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/mfa/disable", response_model=UserRead)
def disable_mfa(db: DbSession, current_user: CurrentUser) -> UserRead:
    current_user.mfa_enabled = False
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/sessions")
def sessions(db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    rows = list(
        db.scalars(
            select(AuthSession)
            .where(AuthSession.user_id == current_user.id)
            .order_by(AuthSession.created_at.desc())
        )
    )
    return {
        "items": [
            {
                "id": session.id,
                "user_agent": session.user_agent,
                "ip_address": session.ip_address,
                "created_at": session.created_at,
                "expires_at": session.expires_at,
                "revoked_at": session.revoked_at,
                "active": session.revoked_at is None,
            }
            for session in rows
        ]
    }


@router.get("/login-history")
def login_history(db: DbSession, current_user: CurrentUser) -> dict[str, object]:
    rows = list(
        db.scalars(
            select(AuthSession)
            .where(AuthSession.user_id == current_user.id)
            .order_by(AuthSession.created_at.desc())
            .limit(25)
        )
    )
    return {
        "items": [
            {
                "logged_in_at": session.created_at,
                "ip_address": session.ip_address,
                "device": session.user_agent,
            }
            for session in rows
        ]
    }


@router.get("/security-policy")
def security_policy(_: CurrentUser) -> dict[str, object]:
    return {
        "password_min_length": 8,
        "access_token_expire_minutes": settings.access_token_expire_minutes,
        "refresh_token_expire_days": settings.refresh_token_expire_days,
        "mfa_supported": True,
        "session_tracking": True,
        "jwt_algorithm": settings.jwt_algorithm,
    }
