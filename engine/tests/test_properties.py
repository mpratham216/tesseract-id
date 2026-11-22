"""Property tests for the engine skeleton (C0-S4)."""

import string

from fastapi.testclient import TestClient
from hypothesis import given, settings
from hypothesis import strategies as st

from tesseract_engine.main import app

client = TestClient(app)

_SEGMENT_ALPHABET = string.ascii_letters + string.digits + "-_~"

# Routes that legitimately resolve (FastAPI serves interactive docs by default; C0 allows them).
RESERVED: frozenset[str] = frozenset(
    {"health", "docs", "redoc", "openapi.json", "docs/oauth2-redirect"}
)

segments: st.SearchStrategy[str] = st.text(
    alphabet=_SEGMENT_ALPHABET, min_size=1, max_size=40
).filter(lambda s: s not in RESERVED)

# Header-safe visible ASCII (no CR/LF/NUL, no leading/trailing whitespace).
request_ids: st.SearchStrategy[str] = st.text(
    alphabet=string.ascii_letters + string.digits + "-_.:/=+",
    min_size=1,
    max_size=128,
)


@settings(max_examples=50, deadline=None)
@given(segment=segments)
def test_unknown_paths_never_5xx(segment: str) -> None:
    response = client.get(f"/{segment}")
    assert response.status_code < 500
    assert response.status_code == 404


@settings(max_examples=50, deadline=None)
@given(request_id=request_ids)
def test_health_ignores_request_id_header(request_id: str) -> None:
    response = client.get("/health", headers={"X-Request-ID": request_id})
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
