"""Exercise 18.1: a search endpoint.

Add GET /books/search?q=... that returns books whose title or author contains
q, ignoring case. q is required and must be 2 to 50 characters long.
Declare it before /books/{book_id}, or "search" would be read as a book id.
"""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Query

app = FastAPI()

BOOKS = [
    {"id": 1, "title": "Godaan", "author": "Premchand"},
    {"id": 2, "title": "Wings of Fire", "author": "A. P. J. Abdul Kalam"},
    {"id": 3, "title": "The Guide", "author": "R. K. Narayan"},
    {"id": 4, "title": "Malgudi Days", "author": "R. K. Narayan"},
]


@app.get("/books/search")
def search(q: Annotated[str, Query(min_length=2, max_length=50)]) -> list[dict]:
    needle = q.casefold()
    return [
        b
        for b in BOOKS
        if needle in b["title"].casefold() or needle in b["author"].casefold()
    ]


@app.get("/books/{book_id}")
def get_book(book_id: int) -> dict:
    for book in BOOKS:
        if book["id"] == book_id:
            return book
    raise HTTPException(404, f"Book {book_id} not found")
