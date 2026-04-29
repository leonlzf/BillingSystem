from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import deps as api_deps
from app.api.routes import auth as auth_routes
from app.core.security import create_access_token
from app.db.base import Base
from app.db.models import UserRole
from app.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    """
    Make integration tests independent from external Postgres by overriding `get_db`
    to use a SQLite in-memory database.
    """

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # keep the same in-memory connection alive
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Import models so SQLAlchemy registers them on Base.metadata
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Session:
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    previous_overrides = dict(app.dependency_overrides)
    app.dependency_overrides[api_deps.get_db] = override_get_db
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


@pytest.fixture(autouse=True)
def patch_auth_password_bcrypt(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Your runtime environment's `passlib[bcrypt]` backend appears broken, which prevents
    `/auth/register` and `/auth/login` success flows.

    For API contract tests, we don't need bcrypt itself; we only need deterministic
    password hashing/verification to allow the endpoints to exercise their logic.
    """

    def fake_hash_password(password: str) -> str:
        return f"fakehash::{password}"

    def fake_verify_password(plain_password: str, password_hash: str) -> bool:
        return password_hash == fake_hash_password(plain_password)

    # `app.api.routes.auth` imports these functions by name, so we patch them there.
    monkeypatch.setattr(auth_routes, "hash_password", fake_hash_password)
    monkeypatch.setattr(auth_routes, "verify_password", fake_verify_password)


def _api_error(resp, *, status_code: int, code: str, message: str | None = None) -> None:
    assert resp.status_code == status_code
    payload = resp.json()
    assert payload["error"]["code"] == code
    if message is not None:
        assert payload["error"]["message"] == message


def test_version_returns_expected_shape(client: TestClient) -> None:
    resp = client.get("/version")
    assert resp.status_code == 200
    payload = resp.json()
    assert "gitSha" in payload
    assert "env" in payload
    assert isinstance(payload["gitSha"], str)
    assert isinstance(payload["env"], str)


def test_health_ok_with_test_db(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["status"] == "ok"
    assert payload["db"] == "ok"


def test_auth_register_validation_email_and_password(client: TestClient) -> None:
    # Invalid email format
    resp = client.post("/auth/register", json={"email": "not-an-email", "password": "password1"})
    _api_error(resp, status_code=422, code="VALIDATION_ERROR", message="Invalid request")

    # Password too short (< 8)
    resp = client.post("/auth/register", json={"email": "a@example.com", "password": "short7"})
    _api_error(resp, status_code=422, code="VALIDATION_ERROR", message="Invalid request")


def test_auth_register_success_and_conflict(client: TestClient) -> None:
    email = f"user_{uuid.uuid4().hex[:10]}@example.com"

    resp1 = client.post("/auth/register", json={"email": email, "password": "password123"})
    assert resp1.status_code == 200
    p1 = resp1.json()
    assert p1["token_type"] == "bearer"
    assert "access_token" in p1
    assert p1["user"]["email"] == email
    assert p1["user"]["role"] == UserRole.CUSTOMER_USER.value
    assert isinstance(p1["user"]["id"], int)

    # Register again should fail (unique email conflict)
    resp2 = client.post("/auth/register", json={"email": email, "password": "password123"})
    _api_error(resp2, status_code=409, code="CONFLICT", message="Email already registered")


def test_auth_login_validation_and_credentials(client: TestClient) -> None:
    email = f"user_{uuid.uuid4().hex[:10]}@example.com"
    client.post("/auth/register", json={"email": email, "password": "password123"}).raise_for_status()

    # Wrong password => 401
    resp = client.post("/auth/login", json={"email": email, "password": "wrongpassword123"})
    _api_error(resp, status_code=401, code="UNAUTHORIZED", message="Invalid credentials")

    # Payload validation error (password too short)
    resp = client.post("/auth/login", json={"email": email, "password": "short7"})
    _api_error(resp, status_code=422, code="VALIDATION_ERROR", message="Invalid request")


def test_auth_login_success(client: TestClient) -> None:
    email = f"user_{uuid.uuid4().hex[:10]}@example.com"
    client.post("/auth/register", json={"email": email, "password": "password123"}).raise_for_status()

    resp = client.post("/auth/login", json={"email": email, "password": "password123"})
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["token_type"] == "bearer"
    assert "access_token" in payload


def test_auth_me_requires_auth_and_validates_token(client: TestClient) -> None:
    # Missing Authorization header
    resp = client.get("/auth/me")
    _api_error(resp, status_code=401, code="UNAUTHORIZED", message="Missing bearer token")

    # Invalid token
    resp = client.get("/auth/me", headers={"Authorization": "Bearer not-a-jwt"})
    _api_error(resp, status_code=401, code="UNAUTHORIZED", message="Invalid token")


def test_auth_me_returns_user_from_token(client: TestClient) -> None:
    token = create_access_token(subject="123", role=UserRole.ADMIN.value)
    resp = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["id"] == 123
    assert payload["role"] == UserRole.ADMIN.value


@pytest.mark.parametrize(
    "path,method,role",
    [
        ("/customers", "post", UserRole.CUSTOMER_USER.value),  # forbidden by role
        ("/customers", "get", UserRole.CUSTOMER_USER.value),  # forbidden by role
        ("/customers/1", "get", UserRole.CUSTOMER_USER.value),  # forbidden by role
        ("/customers/1", "patch", UserRole.CUSTOMER_USER.value),  # forbidden by role
    ],
)
def test_customers_role_gateways(client: TestClient, path: str, method: str, role: str) -> None:
    token = create_access_token(subject="1", role=role)
    headers = {"Authorization": f"Bearer {token}"}

    resp = getattr(client, method)(path, headers=headers)
    _api_error(resp, status_code=403, code="FORBIDDEN", message="Forbidden")


def test_customers_requires_admin_role_and_returns_501(client: TestClient) -> None:
    # Missing token
    resp = client.get("/customers")
    _api_error(resp, status_code=401, code="UNAUTHORIZED", message="Missing bearer token")

    # Admin role => passes auth then hits not-implemented handler
    token = create_access_token(subject="1", role=UserRole.ADMIN.value)
    resp = client.get("/customers", headers={"Authorization": f"Bearer {token}"})
    _api_error(resp, status_code=501, code="INTERNAL_ERROR", message="Not implemented yet")


def test_customers_path_param_validation(client: TestClient) -> None:
    token = create_access_token(subject="1", role=UserRole.ADMIN.value)
    resp = client.get("/customers/not-an-int", headers={"Authorization": f"Bearer {token}"})
    _api_error(resp, status_code=422, code="VALIDATION_ERROR", message="Invalid request")


def test_invoices_role_gateways_and_not_implemented(client: TestClient) -> None:
    # Customer user allowed for invoice read endpoints
    token_customer = create_access_token(subject="1", role=UserRole.CUSTOMER_USER.value)
    resp = client.get("/invoices", headers={"Authorization": f"Bearer {token_customer}"})
    _api_error(resp, status_code=501, code="INTERNAL_ERROR", message="Not implemented yet")

    # But customer user forbidden for invoice patch
    resp = client.patch("/invoices/1", headers={"Authorization": f"Bearer {token_customer}"})
    _api_error(resp, status_code=403, code="FORBIDDEN", message="Forbidden")

    # Admin passes for create/list/get/patch
    token_admin = create_access_token(subject="1", role=UserRole.ADMIN.value)
    resp = client.post("/invoices", headers={"Authorization": f"Bearer {token_admin}"})
    _api_error(resp, status_code=501, code="INTERNAL_ERROR", message="Not implemented yet")


def test_invoices_path_param_validation(client: TestClient) -> None:
    token = create_access_token(subject="1", role=UserRole.ADMIN.value)
    resp = client.get("/invoices/not-an-int", headers={"Authorization": f"Bearer {token}"})
    _api_error(resp, status_code=422, code="VALIDATION_ERROR", message="Invalid request")


def test_payments_idempotency_key_and_role_gate(client: TestClient) -> None:
    # Missing idempotency key (even with a valid token)
    token = create_access_token(subject="1", role=UserRole.ADMIN.value)
    resp = client.post("/payments", headers={"Authorization": f"Bearer {token}"})
    _api_error(resp, status_code=400, code="VALIDATION_ERROR", message="Missing Idempotency-Key header")

    # Wrong role => 403, idempotency check is not reached
    token_customer = create_access_token(subject="1", role=UserRole.CUSTOMER_USER.value)
    resp = client.post("/payments", headers={"Authorization": f"Bearer {token_customer}"})
    _api_error(resp, status_code=403, code="FORBIDDEN", message="Forbidden")

    # Correct role + correct header => passes auth + hits not-implemented handler
    resp = client.post(
        "/payments",
        headers={"Authorization": f"Bearer {token}", "Idempotency-Key": "abc123"},
    )
    _api_error(resp, status_code=501, code="INTERNAL_ERROR", message="Not implemented yet")


def test_ledger_role_gate_and_501(client: TestClient) -> None:
    # Missing token
    resp = client.get("/ledger")
    _api_error(resp, status_code=401, code="UNAUTHORIZED", message="Missing bearer token")

    # Wrong role
    token_customer = create_access_token(subject="1", role=UserRole.CUSTOMER_USER.value)
    resp = client.get("/ledger", headers={"Authorization": f"Bearer {token_customer}"})
    _api_error(resp, status_code=403, code="FORBIDDEN", message="Forbidden")

    # Correct role
    token_accountant = create_access_token(subject="1", role=UserRole.ACCOUNTANT.value)
    resp = client.get("/ledger", headers={"Authorization": f"Bearer {token_accountant}"})
    _api_error(resp, status_code=501, code="INTERNAL_ERROR", message="Not implemented yet")


def test_jobs_reconcile_role_gate_and_501(client: TestClient) -> None:
    # Wrong role
    token_customer = create_access_token(subject="1", role=UserRole.CUSTOMER_USER.value)
    resp = client.post("/jobs/reconcile", headers={"Authorization": f"Bearer {token_customer}"})
    _api_error(resp, status_code=403, code="FORBIDDEN", message="Forbidden")

    # Correct role
    token_admin = create_access_token(subject="1", role=UserRole.ADMIN.value)
    resp = client.post("/jobs/reconcile", headers={"Authorization": f"Bearer {token_admin}"})
    _api_error(resp, status_code=501, code="INTERNAL_ERROR", message="Not implemented yet")

