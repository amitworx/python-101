"""The document assistant as a web service.

uv run fastapi dev chapters/ch24-local-models-agents-integration/07-capstone-document-assistant/api.py
"""

import os
import secrets
from functools import lru_cache
from typing import Annotated

from assistant import DocumentAssistant, make_assistant
from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.concurrency import run_in_threadpool
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

app = FastAPI(title="Document assistant")


@lru_cache
def get_assistant() -> DocumentAssistant:
    return make_assistant()  # built once, on the first request


def require_key(
    key: Annotated[
        str | None, Security(APIKeyHeader(name="X-API-Key", auto_error=False))
    ],
) -> None:
    expected = os.environ.get("DOCS_API_KEY", "")
    if (
        not expected
        or not key
        or not secrets.compare_digest(key.encode(), expected.encode())
    ):
        raise HTTPException(401, "Missing or wrong X-API-Key")


Assistant = Annotated[DocumentAssistant, Depends(get_assistant)]


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class CitationOut(BaseModel):
    number: int
    source: str
    heading: str


class AnswerOut(BaseModel):
    answer: str
    citations: list[CitationOut]


@app.get("/documents", dependencies=[Depends(require_key)])
def documents(assistant: Assistant) -> list[str]:
    return assistant.documents()


@app.post("/ask", dependencies=[Depends(require_key)])
async def ask(body: Question, assistant: Assistant) -> AnswerOut:
    # the assistant uses the synchronous SDK, so run it in a worker thread (Chapter 16)
    result = await run_in_threadpool(assistant.ask, body.question)
    # warnings go to the logs and reviewers, not to the caller
    return AnswerOut(
        answer=result.answer,
        citations=[CitationOut(**vars(c)) for c in result.citations],
    )
