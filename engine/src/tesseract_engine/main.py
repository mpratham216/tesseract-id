"""FastAPI application entry point."""

from fastapi import FastAPI

app = FastAPI(title="Tesseract Engine")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}
