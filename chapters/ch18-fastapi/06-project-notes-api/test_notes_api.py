from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from notes_app import create_app
from notes_settings import Settings, get_settings

KEY = "test-" + "k3y" * 4
AUTH = {"X-API-Key": KEY}


@pytest.fixture
def app(tmp_path: Path) -> Iterator[FastAPI]:
    app = create_app()
    settings = Settings(
        db_path=str(tmp_path / "notes.db"), api_key=KEY, max_page_size=3
    )
    app.dependency_overrides[get_settings] = lambda: settings
    yield app


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app, headers=AUTH) as c:
        yield c


def add(
    client: TestClient, title: str, body: str = "", tags: list[str] | None = None
) -> dict:
    response = client.post(
        "/notes", json={"title": title, "body": body, "tags": tags or []}
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_health_needs_no_key(app: FastAPI) -> None:
    with TestClient(app) as anonymous:
        assert anonymous.get("/health").json() == {"status": "ok"}
        assert anonymous.get("/notes").status_code == 401


def test_create_and_get(client: TestClient) -> None:
    note = add(client, "  Buy milk ", "Two litres", ["Home", "shopping ", "home"])
    assert note["id"] == 1
    assert note["title"] == "Buy milk"
    assert note["tags"] == ["home", "shopping"]
    assert note["created_at"] == note["updated_at"]
    assert client.get("/notes/1").json() == note


def test_missing_note_is_404_everywhere(client: TestClient) -> None:
    assert client.get("/notes/9").json() == {"detail": "Note 9 not found"}
    assert client.patch("/notes/9", json={"title": "x"}).status_code == 404
    assert client.delete("/notes/9").status_code == 404


def test_update_only_changes_sent_fields(client: TestClient) -> None:
    add(client, "Draft", "old body", ["work"])
    note = client.patch("/notes/1", json={"body": "new body"}).json()
    assert (note["title"], note["body"], note["tags"]) == (
        "Draft",
        "new body",
        ["work"],
    )
    assert note["updated_at"] >= note["created_at"]


def test_delete(client: TestClient) -> None:
    add(client, "Temp")
    assert client.delete("/notes/1").status_code == 204
    assert client.get("/notes/1").status_code == 404


def test_search_tag_and_pagination(client: TestClient) -> None:
    add(client, "Python notes", "generators and decorators", ["python"])
    add(client, "Shopping", "milk, atta, dal", ["home"])
    add(
        client,
        "FastAPI",
        "dependencies are just functions; Python types",
        ["python", "web"],
    )
    add(client, "Yoga", "", ["health"])
    assert client.get("/notes", params={"q": "python"}).json()["total"] == 2
    assert [
        n["title"]
        for n in client.get("/notes", params={"tag": "PYTHON"}).json()["items"]
    ] == ["FastAPI", "Python notes"]
    page = client.get("/notes", params={"limit": 50}).json()
    # max_page_size=3
    assert (page["total"], page["limit"], len(page["items"])) == (
        4,
        3,
        3,
    )
    assert len(client.get("/notes", params={"offset": 3}).json()["items"]) == 1


def test_search_is_not_injectable(client: TestClient) -> None:
    add(client, "Secret plan")
    assert client.get("/notes", params={"q": "x' OR '1'='1"}).json()["total"] == 0


def test_tag_counts(client: TestClient) -> None:
    add(client, "a", tags=["python", "web"])
    add(client, "b", tags=["python"])
    assert client.get("/notes/tags").json() == {"python": 2, "web": 1}


@pytest.mark.parametrize(
    "bad",
    [
        {"title": ""},
        {"title": "x" * 121},
        {"title": "ok", "tags": ["t"] * 11},
        {"title": "ok", "colour": "red"},
    ],
)
def test_validation(client: TestClient, bad: dict) -> None:
    assert client.post("/notes", json=bad).status_code == 422


def test_data_survives_restart(app: FastAPI) -> None:
    with TestClient(app, headers=AUTH) as first:
        add(first, "Persistent")
    with TestClient(app, headers=AUTH) as second:
        assert second.get("/notes/1").json()["title"] == "Persistent"


def test_openapi_documents_api_key(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    assert (
        schema["components"]["securitySchemes"]["APIKeyHeader"]["name"] == "X-API-Key"
    )


def test_null_fields_in_patch_are_ignored(client: TestClient) -> None:
    add(client, "Keep me")
    assert client.patch("/notes/1", json={"title": None}).json()["title"] == "Keep me"
