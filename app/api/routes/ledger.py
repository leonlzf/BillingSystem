from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import require_role
from app.core.errors import ApiError

router = APIRouter()


@router.get("")
def list_ledger(_: dict = Depends(require_role("ADMIN", "ACCOUNTANT"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)
