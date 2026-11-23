FROM python:3.13.18-slim@sha256:e48f59cdba69a3cbd9ed2cf0f348d90d45a8d350d98134cf1070bc106ee9ed90 AS build
RUN pip install --no-cache-dir uv==0.13.9
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src src
# shortcut: uvicorn is not in uv.lock yet, pinned here; move it into pyproject when the engine story lands
RUN uv sync --locked --no-dev --no-editable && uv pip install --python .venv uvicorn==0.54.0

FROM python:3.13.18-slim@sha256:e48f59cdba69a3cbd9ed2cf0f348d90d45a8d350d98134cf1070bc106ee9ed90
COPY --from=build /app/.venv /app/.venv
ENV PATH=/app/.venv/bin:$PATH
USER nobody
CMD ["uvicorn", "tesseract_engine.main:app", "--host", "0.0.0.0", "--port", "8000"]
