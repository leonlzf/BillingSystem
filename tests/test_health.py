from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_meta_endpoints_exist():
    client = TestClient(app)
    r1 = client.get("/version")
    assert r1.status_code == 200

    r2 = client.get("/health")
    # Health is expected to reflect DB connectivity; either 200 (db ok) or 500 (db down) is acceptable for skeleton.
    assert r2.status_code in (200, 500)
