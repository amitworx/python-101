"""Chapter 18.6 project: a notes API with FastAPI, Pydantic and SQLite.

Run it:
    NOTES_API_KEY=dev-key-123 uv run fastapi dev chapters/ch18-fastapi/06-project-notes-api/notes_app.py
Then open http://127.0.0.1:8000/docs, click Authorize, and enter the key.
"""

import secrets
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    HTTPException,
    Query,
    Request,
    Security,
    status,
)
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from notes_db import NoteRepository, connect
from notes_models import Note, NoteIn, NotePage, NoteUpdate
from notes_settings import Settings, get_settings

SettingsDep = Annotated[Settings, Depends(get_settings)]
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(
    settings: SettingsDep, key: Annotated[str | None, Security(api_key_header)]
) -> None:
    expected = settings.api_key.get_secret_value()
    # compare_digest takes the same time however much matches, so timing reveals nothing
    if key is None or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing or wrong API key")


def get_repo(settings: SettingsDep) -> Iterator[NoteRepository]:
    conn = connect(settings.db_path)
    try:
        yield NoteRepository(conn)
    finally:
        conn.close()


Repo = Annotated[NoteRepository, Depends(get_repo)]


class NoteNotFound(Exception):
    def __init__(self, note_id: int) -> None:
        self.note_id = note_id


router = APIRouter(
    prefix="/notes", tags=["notes"], dependencies=[Depends(require_api_key)]
)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_note(note: NoteIn, repo: Repo) -> Note:
    return Note(**repo.add(note.title, note.body, note.tags))


@router.get("")
def list_notes(
    repo: Repo,
    settings: SettingsDep,
    q: Annotated[
        str | None, Query(max_length=100, description="Text to search for")
    ] = None,
    tag: str | None = None,
    limit: Annotated[int, Query(ge=1)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> NotePage:
    limit = min(limit, settings.max_page_size)
    total, rows = repo.search(q=q, tag=tag, limit=limit, offset=offset)
    return NotePage(
        total=total, limit=limit, offset=offset, items=[Note(**r) for r in rows]
    )


@router.get("/tags")
def tags(repo: Repo) -> dict[str, int]:
    return repo.tag_counts()


@router.get("/{note_id}")
def get_note(note_id: int, repo: Repo) -> Note:
    note = repo.get(note_id)
    if note is None:
        raise NoteNotFound(note_id)
    return Note(**note)


@router.patch("/{note_id}")
def update_note(note_id: int, changes: NoteUpdate, repo: Repo) -> Note:
    note = repo.update(
        note_id, changes.model_dump(exclude_unset=True, exclude_none=True)
    )
    if note is None:
        raise NoteNotFound(note_id)
    return Note(**note)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, repo: Repo) -> None:
    if not repo.delete(note_id):
        raise NoteNotFound(note_id)


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        settings = app.dependency_overrides.get(get_settings, get_settings)()
        connect(
            settings.db_path
        ).close()  # create the table, and fail fast if the path is unusable
        yield

    app = FastAPI(title="Notes API", version="1.0.0", lifespan=lifespan)
    app.include_router(router)

    @app.exception_handler(NoteNotFound)
    async def note_not_found(request: Request, exc: NoteNotFound) -> JSONResponse:
        return JSONResponse(
            {"detail": f"Note {exc.note_id} not found"}, status_code=404
        )

    @app.get("/health", tags=["meta"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
