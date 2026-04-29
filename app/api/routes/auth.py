from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.errors import ApiError
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import User, UserRole
from app.schemas.auth import AuthLoginIn, AuthLoginOut, AuthMeOut, AuthRegisterIn, AuthRegisterOut

router = APIRouter()


@router.post("/register", response_model=AuthRegisterOut)
def register(payload: AuthRegisterIn, db: Session = Depends(get_db)) -> AuthRegisterOut:
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise ApiError(code="CONFLICT", message="Email already registered", status_code=409)
    user = User(email=payload.email, password_hash=hash_password(payload.password), role=UserRole.CUSTOMER_USER)
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(subject=str(user.id), role=user.role.value)
    return AuthRegisterOut(user={"id": user.id, "email": user.email, "role": user.role.value}, access_token=token, token_type="bearer")


@router.post("/login", response_model=AuthLoginOut)
def login(payload: AuthLoginIn, db: Session = Depends(get_db)) -> AuthLoginOut:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise ApiError(code="UNAUTHORIZED", message="Invalid credentials", status_code=401)
    token = create_access_token(subject=str(user.id), role=user.role.value)
    return AuthLoginOut(access_token=token, token_type="bearer")


@router.get("/me", response_model=AuthMeOut)
def me(user: dict = Depends(get_current_user)) -> AuthMeOut:
    return AuthMeOut(id=int(user["sub"]), role=str(user.get("role", "")))
