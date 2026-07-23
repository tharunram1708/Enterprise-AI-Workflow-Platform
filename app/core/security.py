from datetime import datetime, timedelta, timezone
from hashlib import sha256
from hmac import compare_digest
from uuid import uuid4

import bcrypt
import jwt
from jwt import InvalidTokenError

from app.core.config import settings


class TokenError(Exception):
    """Raised when a JWT is missing required data or cannot be trusted."""


def _password_digest(password: str) -> bytes:
    return sha256(password.encode("utf-8")).digest()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_password_digest(password), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(_password_digest(password), password_hash.encode("utf-8"))


def hash_token(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()


def verify_token_hash(token: str, token_hash: str) -> bool:
    return compare_digest(hash_token(token), token_hash)


def create_token(subject: int, tenant_id: int, role: str, token_type: str, expires_delta: timedelta) -> tuple[str, str]:
    expires_at = datetime.now(timezone.utc) + expires_delta
    token_id = uuid4().hex
    payload = {
        "sub": str(subject),
        "tenant_id": tenant_id,
        "role": role,
        "type": token_type,
        "jti": token_id,
        "exp": expires_at,
    }
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
    return token, token_id


def decode_token(token: str, expected_type: str) -> dict[str, str | int]:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
    except InvalidTokenError as exc:
        raise TokenError("Invalid token") from exc

    if payload.get("type") != expected_type:
        raise TokenError("Unexpected token type")

    if "sub" not in payload or "tenant_id" not in payload or "jti" not in payload:
        raise TokenError("Token is missing required claims")

    return payload
