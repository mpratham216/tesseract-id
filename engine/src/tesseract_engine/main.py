"""FastAPI application entry point."""

from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from tesseract_engine.config import Settings
from tesseract_engine.ir.base import ParseRejection
from tesseract_engine.ir.generated.echo import IdentityIrV0SnapshotEcho
from tesseract_engine.verify import verify

settings = Settings()  # fail fast on invalid TESSERACT_* values

app = FastAPI(title="Tesseract Engine")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}


@app.post("/verify", response_model=IdentityIrV0SnapshotEcho)
async def verify_snapshot(request: Request) -> IdentityIrV0SnapshotEcho | Response:
    """Echo what the engine read from one IR v0 snapshot (VS-A1: no verdict)."""
    try:
        # Off the event loop: parsing a large snapshot must not stall /health.
        return await run_in_threadpool(verify, await request.body())
    except (ParseRejection, ValidationError):
        # Fixed body: input can hold PII.
        return JSONResponse({"error": "rejected"}, status_code=400)
