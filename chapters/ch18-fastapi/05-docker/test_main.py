from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from main import app

HERE = Path(__file__).parent
client = TestClient(app)


def test_greeting_comes_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GREETING", "Namaste")
    assert client.get("/", params={"name": "Asha"}).json() == {
        "message": "Namaste, Asha!"
    }
    monkeypatch.delenv("GREETING")
    assert client.get("/").json() == {"message": "Hello, world!"}


def test_health() -> None:
    assert client.get("/health").json()["status"] == "ok"


def test_dockerfile_follows_good_practice() -> None:
    dockerfile = (HERE / "Dockerfile").read_text()
    assert "uv sync --locked --no-dev" in dockerfile
    assert dockerfile.index("COPY pyproject.toml uv.lock") < dockerfile.index(
        "COPY main.py"
    )  # cache-friendly order
    assert "\nUSER app" in dockerfile  # never run as root
    assert "HEALTHCHECK" in dockerfile
    assert (
        "ENV API_KEY" not in dockerfile and "ARG API_KEY" not in dockerfile
    )  # secrets at run time, not build time


def test_dockerignore_keeps_secrets_and_junk_out() -> None:
    ignored = (HERE / ".dockerignore").read_text().split()
    assert {".env", ".venv/", ".git/"} <= set(ignored)


def test_lock_file_present() -> None:
    assert (HERE / "uv.lock").exists()
