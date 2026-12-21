# syntax=docker/dockerfile:1
# Chapter 18.5: a small, safe image for a FastAPI app, built with uv.

# ---- Stage 1: install dependencies into a virtual environment ----
FROM python:3.14-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
# Copy only the dependency files first: this layer is cached until they change.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY main.py ./

# ---- Stage 2: the runtime image, without uv or build tools ----
FROM python:3.14-slim
RUN useradd --create-home --uid 1000 app
WORKDIR /app
COPY --from=builder --chown=app:app /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
CMD ["fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]
