import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from fastapi.testclient import TestClient

HERE = Path(__file__).parent


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ch18_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_ex1_search() -> None:
    client = TestClient(load("ex1_search_books").app)
    assert [
        b["id"] for b in client.get("/books/search", params={"q": "narayan"}).json()
    ] == [3, 4]
    assert [
        b["id"] for b in client.get("/books/search", params={"q": "FIRE"}).json()
    ] == [2]
    assert client.get("/books/search", params={"q": "x"}).status_code == 422
    assert client.get("/books/search").status_code == 422
    assert client.get("/books/1").json()["title"] == "Godaan"


def test_ex2_middleware() -> None:
    client = TestClient(load("ex2_middleware").app)
    first = client.get("/ping")
    assert len(first.headers["X-Request-ID"]) == 32
    assert float(first.headers["X-Process-Time-ms"]) >= 0
    assert (
        client.get("/ping", headers={"X-Request-ID": "abc-123"}).headers["X-Request-ID"]
        == "abc-123"
    )


def test_ex3_rate_limit() -> None:
    ex3 = load("ex3_rate_limit")
    now = [1000.0]
    client = TestClient(
        ex3.make_app(ex3.RateLimiter(limit=2, window=60, clock=lambda: now[0]))
    )
    asha, ravi = {"X-API-Key": "asha"}, {"X-API-Key": "ravi"}
    assert [client.get("/data", headers=asha).status_code for _ in range(2)] == [
        200,
        200,
    ]
    blocked = client.get("/data", headers=asha)
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == "61"
    assert client.get("/data", headers=ravi).status_code == 200  # limits are per key
    now[0] += 60
    assert client.get("/data", headers=asha).status_code == 200
    assert client.get("/data").status_code == 422  # header required


def test_ex4_etag() -> None:
    client = TestClient(load("ex4_etag").app)
    first = client.get("/notes/1")
    etag = first.headers["ETag"]
    again = client.get("/notes/1", headers={"If-None-Match": etag})
    assert again.status_code == 304
    assert again.content == b""
    assert client.get("/notes/1", headers={"If-None-Match": '"old"'}).status_code == 200
    assert client.get("/notes/2").status_code == 404


def test_ex5_dockerfile() -> None:
    text = (HERE / "ex5_notes.Dockerfile").read_text()
    assert "uv sync --locked --no-dev" in text
    assert "\nUSER app" in text
    assert "NOTES_DB_PATH=/data/notes.db" in text
    assert (
        "NOTES_API_KEY" not in text.split("ENV", 1)[1].split("\n")[0]
    )  # the key is given at run time
