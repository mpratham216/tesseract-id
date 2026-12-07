"""Dev test: an engine bug in the echo must not look like bad input (TES-65 review finding 2)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tesseract_engine.main import app

GOLDEN = Path(__file__).parents[2] / "contracts" / "ir" / "v0" / "golden"


def test_output_model_failure_is_a_server_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("tesseract_engine.verify.ARRAYS", {})  # drifted from EntityCounts
    client = TestClient(app, raise_server_exceptions=False)
    response = client.post("/verify", content=(GOLDEN / "snapshot-minimal.json").read_bytes())
    assert response.status_code == 500
