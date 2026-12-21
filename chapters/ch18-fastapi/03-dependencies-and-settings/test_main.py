from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from main import Settings, app, get_settings
from pydantic import ValidationError

KEY = "test-" + "key" * 4


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    settings = Settings(
        db_path=str(tmp_path / "test.db"), api_key=KEY, page_size_max=20
    )
    app.dependency_overrides[get_settings] = lambda: settings
    try:
        with TestClient(app) as c:  # `with` runs the lifespan (startup and shutdown)
            yield c
    finally:
        app.dependency_overrides.clear()


def test_lifespan_seeds_database(client: TestClient) -> None:
    quotes = client.get("/quotes").json()
    assert [q["author"] for q in quotes] == ["Kalam", "Gandhi", "Tagore"]


def test_pagination(client: TestClient) -> None:
    assert [
        q["id"] for q in client.get("/quotes", params={"limit": 2, "offset": 1}).json()
    ] == [2, 3]
    assert client.get("/quotes", params={"offset": -1}).status_code == 422
    too_many = client.get("/quotes", params={"limit": 21})
    assert too_many.status_code == 422
    assert too_many.json() == {"detail": "limit must be at most 20"}


def test_api_key_required(client: TestClient) -> None:
    params = {"author": "Vivekananda", "text": "Arise, awake."}
    assert client.post("/quotes", params=params).status_code == 401
    assert (
        client.post(
            "/quotes", params=params, headers={"X-API-Key": "wrong"}
        ).status_code
        == 401
    )
    created = client.post("/quotes", params=params, headers={"X-API-Key": KEY})
    assert created.status_code == 201
    assert created.json()["id"] == 4


def test_secret_is_hidden(client: TestClient) -> None:
    body = client.get("/settings").json()
    assert body["api_key"] == "**********"
    assert KEY not in client.get("/settings").text


def test_settings_from_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)  # no .env file here
    monkeypatch.setenv("NOTES_API_KEY", KEY)
    monkeypatch.setenv("NOTES_PAGE_SIZE_MAX", "20")
    settings = Settings()  # type: ignore[call-arg]
    assert settings.page_size_max == 20
    assert settings.api_key.get_secret_value() == KEY


def test_missing_api_key_setting_fails_fast(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("NOTES_API_KEY", raising=False)
    with pytest.raises(ValidationError, match="api_key"):
        Settings()  # type: ignore[call-arg]
