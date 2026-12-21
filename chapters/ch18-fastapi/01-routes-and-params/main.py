"""Chapter 18.1: routes, path parameters and query parameters with FastAPI.

Run it (auto-reloads when you save):
    uv run fastapi dev chapters/ch18-fastapi/01-routes-and-params/main.py
Then open http://127.0.0.1:8000/docs for the interactive documentation.
"""

from enum import StrEnum
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query

app = FastAPI(title="Bookshop API", version="1.0.0")

BOOKS = {
    1: {
        "id": 1,
        "title": "Godaan",
        "author": "Premchand",
        "genre": "fiction",
        "price": 299,
    },
    2: {
        "id": 2,
        "title": "Wings of Fire",
        "author": "A. P. J. Abdul Kalam",
        "genre": "biography",
        "price": 350,
    },
    3: {
        "id": 3,
        "title": "The Guide",
        "author": "R. K. Narayan",
        "genre": "fiction",
        "price": 250,
    },
    4: {
        "id": 4,
        "title": "Discovery of India",
        "author": "Jawaharlal Nehru",
        "genre": "history",
        "price": 499,
    },
    5: {
        "id": 5,
        "title": "Malgudi Days",
        "author": "R. K. Narayan",
        "genre": "fiction",
        "price": 199,
    },
}


class Genre(StrEnum):
    fiction = "fiction"
    biography = "biography"
    history = "history"


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Welcome to the bookshop", "docs": "/docs"}


@app.get("/books")
def list_books(
    genre: Genre | None = None,  # optional query parameter: /books?genre=fiction
    max_price: Annotated[
        int | None, Query(gt=0, description="Only books at or below this price")
    ] = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> list[dict]:
    books = list(BOOKS.values())
    if genre is not None:
        books = [b for b in books if b["genre"] == genre]
    if max_price is not None:
        books = [b for b in books if b["price"] <= max_price]
    return books[:limit]


@app.get("/books/{book_id}")
def get_book(book_id: Annotated[int, Path(ge=1)]) -> dict:
    book = BOOKS.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    return book


@app.get("/genres/{genre}/count")
def count_genre(genre: Genre) -> dict[str, str | int]:
    return {"genre": genre, "count": sum(b["genre"] == genre for b in BOOKS.values())}


def demo() -> None:
    """Call the API in-process, the way the tests do, and print the answers."""
    from fastapi.testclient import TestClient

    client = TestClient(app)
    for url in [
        "/books/2",
        "/books?genre=fiction&max_price=260",
        "/books/99",
        "/books/abc",
        "/genres/poetry/count",
    ]:
        response = client.get(url)
        print(f"GET {url} -> {response.status_code}")
        print("   ", response.json())


if __name__ == "__main__":
    demo()
