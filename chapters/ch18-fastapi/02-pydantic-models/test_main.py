import pytest
from fastapi.testclient import TestClient
from main import app, reset

client = TestClient(app)
GODAAN = {"title": "Godaan", "author": "Premchand", "price": 299}


@pytest.fixture(autouse=True)
def empty_shop() -> None:
    reset()


def test_create_returns_201_and_hides_internal_fields() -> None:
    response = client.post(
        "/books", json=GODAAN | {"tags": ["Classic", " hindi", "classic"]}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["tags"] == ["classic", "hindi"]
    assert "supplier_cost" not in body
    assert body["created_at"].endswith("Z") or "+00:00" in body["created_at"]


def test_strings_are_stripped() -> None:
    assert (
        client.post("/books", json=GODAAN | {"title": "  Godaan  "}).json()["title"]
        == "Godaan"
    )


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"title": ""}, "title"),
        ({"price": 0}, "price"),
        ({"price": "lots"}, "price"),
        ({"isbn": "12345"}, "isbn"),
        ({"colour": "red"}, "colour"),  # extra="forbid"
    ],
)
def test_invalid_input_is_422_with_location(change: dict, field: str) -> None:
    response = client.post("/books", json=GODAAN | change)
    assert response.status_code == 422
    assert ["body", field] in [e["loc"] for e in response.json()["detail"]]


def test_patch_changes_only_sent_fields() -> None:
    client.post("/books", json=GODAAN)
    body = client.patch("/books/1", json={"price": 249}).json()
    assert (body["title"], body["price"]) == ("Godaan", 249)


def test_patch_validates_too() -> None:
    client.post("/books", json=GODAAN)
    assert client.patch("/books/1", json={"price": -1}).status_code == 422


def test_delete_then_404() -> None:
    client.post("/books", json=GODAAN)
    response = client.delete("/books/1")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/books/1").status_code == 404
    assert client.delete("/books/1").status_code == 404


def test_openapi_schema_uses_models() -> None:
    schemas = client.get("/openapi.json").json()["components"]["schemas"]
    assert {"BookIn", "BookOut", "BookUpdate"} <= set(schemas)
    assert "supplier_cost" not in schemas["BookOut"]["properties"]


def test_patch_tidies_tags() -> None:
    client.post("/books", json=GODAAN)
    assert client.patch("/books/1", json={"tags": ["B", "a "]}).json()["tags"] == [
        "a",
        "b",
    ]


def test_patch_ignores_null_and_rejects_blank_title():
    book = {"title": "Godaan", "author": "Premchand", "price": 299, "tags": ["hindi"]}
    url = f"/books/{client.post('/books', json=book).json()['id']}"
    body = client.patch(url, json={"price": None, "tags": None}).json()
    assert (body["price"], body["tags"]) == (299, ["hindi"])
    assert client.patch(url, json={"title": "   "}).status_code == 422
