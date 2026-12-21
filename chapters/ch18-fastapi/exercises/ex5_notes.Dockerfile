# Exercise 18.5: a Dockerfile for the notes API (Chapter 18.6).
# Build from the repository root, where pyproject.toml and uv.lock live:
#   docker build -f chapters/ch18-fastapi/exercises/ex5_notes.Dockerfile -t notes-api .
#   docker run --rm -p 8000:8000 -e NOTES_API_KEY=change-me -v notes-data:/data notes-api
FROM python:3.14-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY chapters/ch14-tooling/06-project-package-todo/ chapters/ch14-tooling/06-project-package-todo/
RUN uv sync --locked --no-dev --no-install-project
COPY chapters/ch18-fastapi/06-project-notes-api/notes_*.py ./

FROM python:3.14-slim
RUN useradd --create-home --uid 1000 app && mkdir /data && chown app:app /data
WORKDIR /app
COPY --from=builder --chown=app:app /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 NOTES_DB_PATH=/data/notes.db
USER app
VOLUME ["/data"]
EXPOSE 8000
HEALTHCHECK CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
CMD ["fastapi", "run", "notes_app.py", "--host", "0.0.0.0", "--port", "8000"]
