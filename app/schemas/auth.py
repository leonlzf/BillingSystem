from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field


class AuthRegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthLoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthLoginOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str


class AuthRegisterOut(BaseModel):
    user: UserOut
    access_token: str
    token_type: str = "bearer"


class AuthMeOut(BaseModel):
    id: int
    role: str
