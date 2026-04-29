from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import require_role
from app.core.errors import ApiError

router = APIRouter()


@router.post("")
def create_invoice(_: dict = Depends(require_role("ADMIN", "ACCOUNTANT"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)


@router.get("")
def list_invoices(_: dict = Depends(require_role("ADMIN", "ACCOUNTANT", "CUSTOMER_USER"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)


@router.get("/{invoiceId}")
def get_invoice(invoiceId: int, _: dict = Depends(require_role("ADMIN", "ACCOUNTANT", "CUSTOMER_USER"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)


@router.patch("/{invoiceId}")
def patch_invoice(invoiceId: int, _: dict = Depends(require_role("ADMIN", "ACCOUNTANT"))):
    raise ApiError(code="INTERNAL_ERROR", message="Not implemented yet", status_code=501)
