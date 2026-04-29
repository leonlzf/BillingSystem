from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import require_role
from app.core.errors import ApiError

router = APIRouter()


@router.post("")
def create_customer(_: dict = Depends(require_role("ADMIN"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)


@router.get("")
def list_customers(_: dict = Depends(require_role("ADMIN"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)


@router.get("/{customerId}")
def get_customer(customerId: int, _: dict = Depends(require_role("ADMIN"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)


@router.patch("/{customerId}")
def patch_customer(customerId: int, _: dict = Depends(require_role("ADMIN"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)
