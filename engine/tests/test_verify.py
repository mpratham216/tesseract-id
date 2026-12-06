"""Acceptance tests: POST /verify echoes what the engine read (VS-A1 plan section 6, tests 2-4).

Seam S2: the HTTP endpoint through the FastAPI TestClient. The body is raw bytes; the response
is compared as parsed JSON (byte equality is asserted at the platform seam, test 6).
"""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tesseract_engine.ir.base import strict_loads
from tesseract_engine.main import app

IR = Path(__file__).parents[2] / "contracts" / "ir" / "v0"
client = TestClient(app)


@pytest.mark.parametrize("snapshot", ["minimal", "full"])
def test_echo_equals_the_golden(snapshot: str) -> None:
    body = (IR / "golden" / f"snapshot-{snapshot}.json").read_bytes()
    response = client.post("/verify", content=body)
    assert response.status_code == 200
    expected = strict_loads((IR / "golden" / f"echo-{snapshot}.json").read_text("utf-8"))
    assert strict_loads(response.text) == expected


def test_minimal_snapshot_counts_every_entity_type_as_zero() -> None:
    body = (IR / "golden" / "snapshot-minimal.json").read_bytes()
    counts = strict_loads(client.post("/verify", content=body).text)["counts"]
    assert len(counts) == 11
    assert set(counts.values()) == {0}


@pytest.mark.parametrize(
    "name", ["duplicate-key.json", "byte-order-mark.json", "extra-property.json"]
)
def test_invalid_snapshot_is_rejected_without_echoing_input(name: str) -> None:
    body = (IR / "invalid" / name).read_bytes()
    response = client.post("/verify", content=body)
    assert response.status_code == 400
    text = body.decode("utf-8", errors="replace")
    for token in set(re.findall(r"[A-Za-z0-9_/.-]{6,}", text)):
        assert token not in response.text, token


def test_invalid_utf8_is_rejected() -> None:
    valid = (IR / "golden" / "snapshot-minimal.json").read_bytes()
    response = client.post("/verify", content=valid.replace(b"entra", b"\xff\xfe\xfa", 1))
    assert response.status_code == 400
