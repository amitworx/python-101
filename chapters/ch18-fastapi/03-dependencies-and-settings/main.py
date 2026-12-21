"""Chapter 18.3: dependencies, settings and a database connection per request.

Run it:
    NOTES_API_KEY=dev-key-123 uv run fastapi dev chapters/ch18-fastapi/03-dependencies-and-settings/main.py
"""

import secrets
import sqlite3
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Security, status
from fastapi.security import APIKeyHeader
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read from environment variables (NOTES_DB_PATH, ...) or a .env file."""

    model_config = SettingsConfigDict(
        env_prefix="NOTES_", env_file=".env", extra="ignore"
    )

    db_path: str = "quotes.db"
    api_key: SecretStr  # required: the app refuses to start without it
    page_size_max: int = 50


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # values come from the environment


SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_db(settings: SettingsDep) -> Iterator[sqlite3.Connection]:
    """A dependency with cleanup: code after `yield` runs when the request is done."""
    conn = sqlite3.connect(settings.db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


DB = Annotated[sqlite3.Connection, Depends(get_db)]


@dataclass
class Page:
    limit: int
    offset: int


def pagination(
    settings: SettingsDep,
    limit: Annotated[int, Query(ge=1)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Page:
    """A reusable dependency: any route that takes Page gets ?limit=&offset= checked."""
    if limit > settings.page_size_max:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"limit must be at most {settings.page_size_max}",
        )
    return Page(limit, offset)


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(
    settings: SettingsDep, key: Annotated[str | None, Security(api_key_header)]
) -> None:
    expected = settings.api_key.get_secret_value()
    # compare_digest takes the same time however much matches, so timing reveals nothing
    if key is None or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing or wrong API key")


def init_db(path: str) -> None:
    with sqlite3.connect(path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS quotes (id INTEGER PRIMARY KEY, author TEXT NOT NULL, text TEXT NOT NULL)"
        )
        if conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO quotes (author, text) VALUES (?, ?)",
                [
                    ("Kalam", "Dream, dream, dream."),
                    ("Gandhi", "Be the change you wish to see."),
                    ("Tagore", "Faith is the bird that feels the light."),
                ],
            )
    conn.close()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Runs once at startup. Look up the override first so tests can swap the settings.
    settings = app.dependency_overrides.get(get_settings, get_settings)()
    init_db(settings.db_path)
    yield
    # code here runs once at shutdown


app = FastAPI(title="Quotes API", lifespan=lifespan)


@app.get("/quotes")
def list_quotes(db: DB, page: Annotated[Page, Depends(pagination)]) -> list[dict]:
    rows = db.execute(
        "SELECT id, author, text FROM quotes ORDER BY id LIMIT ? OFFSET ?",
        (page.limit, page.offset),
    )
    return [dict(r) for r in rows]


@app.post("/quotes", status_code=201, dependencies=[Depends(require_api_key)])
def add_quote(db: DB, author: str, text: str) -> dict:
    with db:
        cursor = db.execute(
            "INSERT INTO quotes (author, text) VALUES (?, ?)", (author, text)
        )
    return {"id": cursor.lastrowid, "author": author, "text": text}


@app.get("/settings")
def show_settings(settings: SettingsDep) -> dict:
    return settings.model_dump()  # SecretStr shows as '**********'
