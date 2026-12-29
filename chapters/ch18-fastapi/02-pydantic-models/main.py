"""Chapter 18.2: request and response models with Pydantic.

Run it:
    uv run fastapi dev chapters/ch18-fastapi/02-pydantic-models/main.py
"""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

app = FastAPI(title="Bookshop API with models")


class BookIn(BaseModel):
    """What a client sends to create a book."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: Annotated[str, Field(min_length=1, max_length=200)]
    author: Annotated[str, Field(min_length=1, max_length=100)]
    price: Annotated[int, Field(gt=0, le=100_000, description="Price in rupees")]
    isbn: Annotated[str | None, Field(pattern=r"^\d{13}$")] = None
    tags: list[str] = []

    @field_validator("tags")
    @classmethod
    def tidy_tags(cls, tags: list[str]) -> list[str]:
        return sorted({t.strip().lower() for t in tags if t.strip()})


class BookUpdate(BaseModel):
    """Every field optional: send only what changes (for PATCH)."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: Annotated[str | None, Field(min_length=1, max_length=200)] = None
    author: Annotated[str | None, Field(min_length=1, max_length=100)] = None
    price: Annotated[int | None, Field(gt=0, le=100_000)] = None
    tags: list[str] | None = None


class BookOut(BaseModel):
    """What the API sends back. Internal fields never leave the server."""

    id: int
    title: str
    author: str
    price: int
    isbn: str | None
    tags: list[str]
    created_at: datetime


class Book(BookOut):
    """The stored record, with a field clients must not see."""

    supplier_cost: int


BOOKS: dict[int, Book] = {}


def reset() -> None:
    BOOKS.clear()


@app.post("/books", status_code=status.HTTP_201_CREATED)
def create_book(book: BookIn) -> BookOut:
    new_id = max(BOOKS, default=0) + 1
    stored = Book(
        id=new_id,
        created_at=datetime.now(UTC),
        supplier_cost=round(book.price * 0.6),
        **book.model_dump(),
    )
    BOOKS[new_id] = stored
    return stored  # the return type BookOut filters out supplier_cost


@app.get("/books/{book_id}")
def get_book(book_id: int) -> BookOut:
    if book_id not in BOOKS:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Book {book_id} not found")
    return BOOKS[book_id]


@app.patch("/books/{book_id}")
def update_book(book_id: int, changes: BookUpdate) -> BookOut:
    if book_id not in BOOKS:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Book {book_id} not found")
    data = changes.model_dump(exclude_unset=True, exclude_none=True)  # only real values
    if "tags" in data:
        data["tags"] = BookIn.tidy_tags(data["tags"])
    BOOKS[book_id] = BOOKS[book_id].model_copy(update=data)
    return BOOKS[book_id]


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int) -> None:
    if BOOKS.pop(book_id, None) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Book {book_id} not found")


def demo() -> None:
    from fastapi.testclient import TestClient

    client = TestClient(app)
    created = client.post(
        "/books",
        json={
            "title": "  Godaan ",
            "author": "Premchand",
            "price": 299,
            "tags": ["Classic", "hindi", "classic "],
        },
    )
    print(created.status_code, created.json())
    bad = client.post(
        "/books", json={"title": "", "author": "X", "price": -5, "colour": "red"}
    )
    print(bad.status_code)
    for error in bad.json()["detail"]:
        print("   ", error["loc"], "-", error["msg"])
    patched = client.patch("/books/1", json={"price": 249})
    print(patched.status_code, patched.json()["price"], patched.json()["title"])
    print(client.delete("/books/1").status_code, client.get("/books/1").status_code)


if __name__ == "__main__":
    demo()
