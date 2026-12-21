"""Exercise 18.4: conditional requests with ETag.

GET /notes/{id} returns an ETag header (a hash of the note). If the client
sends If-None-Match with the same value, answer 304 Not Modified with no body,
which saves bandwidth for clients that already have the latest copy.
"""

import hashlib
import json
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Response, status

app = FastAPI()
NOTES = {1: {"id": 1, "title": "Read Chapter 18", "body": "ETags"}}


def etag_for(note: dict) -> str:
    digest = hashlib.sha256(json.dumps(note, sort_keys=True).encode()).hexdigest()[:16]
    return f'"{digest}"'  # ETags are quoted strings


@app.get("/notes/{note_id}", response_model=None)  # returns either a dict or a bare 304
def get_note(
    note_id: int,
    response: Response,
    if_none_match: Annotated[str | None, Header()] = None,
) -> dict | Response:
    note = NOTES.get(note_id)
    if note is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    etag = etag_for(note)
    if if_none_match == etag:
        return Response(
            status_code=status.HTTP_304_NOT_MODIFIED, headers={"ETag": etag}
        )
    response.headers["ETag"] = etag
    return note
