from __future__ import annotations

from fastapi import APIRouter, Depends, Header

from app.api.deps import require_role
from app.core.errors import ApiError

router = APIRouter()


@router.post("")
def create_payment(
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    _: dict = Depends(require_role("ADMIN", "ACCOUNTANT")),
):
    if not idempotency_key:
        raise ApiError(code="VALIDATION_ERROR", message="Missing Idempotency-Key header", status_code=400)
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)
