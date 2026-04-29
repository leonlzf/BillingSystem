from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import auth, customers, health, invoices, jobs, ledger, payments, version

api_router = APIRouter()

api_router.include_router(health.router, tags=["meta"])
api_router.include_router(version.router, tags=["meta"])

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(customers.router, prefix="/customers", tags=["customers"])
api_router.include_router(invoices.router, prefix="/invoices", tags=["invoices"])
api_router.include_router(payments.router, prefix="/payments", tags=["payments"])
api_router.include_router(ledger.router, prefix="/ledger", tags=["ledger"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
