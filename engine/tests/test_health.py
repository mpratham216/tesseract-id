"""Acceptance test: engine health endpoint (C0-S4)."""

from fastapi.testclient import TestClient

from tesseract_engine.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
