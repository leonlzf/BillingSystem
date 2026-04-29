from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/version")
def version() -> dict:
    return {"gitSha": settings.git_sha, "env": settings.app_env}
