"""FastAPI application entry point."""

from fastapi import FastAPI

from tesseract_engine.config import Settings

settings = Settings()  # fail fast on invalid TESSERACT_* values

app = FastAPI(title="Tesseract Engine")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}
