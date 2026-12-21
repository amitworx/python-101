from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home() -> None:
    assert client.get("/").json()["docs"] == "/docs"


def test_get_book_converts_path_parameter_to_int() -> None:
    response = client.get("/books/3")
    assert response.status_code == 200
    assert response.json()["title"] == "The Guide"


def test_missing_book_is_404() -> None:
    response = client.get("/books/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Book 99 not found"}


def test_bad_types_are_422() -> None:
    assert client.get("/books/abc").status_code == 422
    assert client.get("/books/0").status_code == 422  # Path(ge=1)
    assert client.get("/books?limit=100").status_code == 422  # Query(le=50)


def test_query_filters() -> None:
    books = client.get("/books", params={"genre": "fiction", "max_price": 260}).json()
    assert [b["title"] for b in books] == ["The Guide", "Malgudi Days"]
    assert len(client.get("/books", params={"limit": 2}).json()) == 2


def test_enum_path_parameter() -> None:
    assert client.get("/genres/fiction/count").json() == {
        "genre": "fiction",
        "count": 3,
    }
    assert client.get("/genres/poetry/count").status_code == 422


def test_openapi_schema_lists_routes() -> None:
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/", "/books", "/books/{book_id}", "/genres/{genre}/count"} <= set(paths)
