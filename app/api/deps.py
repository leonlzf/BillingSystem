from __future__ import annotations

from collections.abc import Generator

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.core.security import decode_token
from app.db.session import create_db_session


def get_db() -> Generator[Session, None, None]:
    db = create_db_session()
    try:
        yield db
    finally:
        db.close()


def get_request_id(x_request_id: str | None = Header(default=None)) -> str | None:
    return x_request_id


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise ApiError(code="UNAUTHORIZED", message="Missing bearer token", status_code=401)
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = decode_token(token)
    except ValueError:
        raise ApiError(code="UNAUTHORIZED", message="Invalid token", status_code=401)
    return payload


def require_role(*roles: str):
    def _dep(user: dict = Depends(get_current_user)) -> dict:
        role = user.get("role")
        if role not in roles:
            raise ApiError(code="FORBIDDEN", message="Forbidden", status_code=403)
        return user

    return _dep
