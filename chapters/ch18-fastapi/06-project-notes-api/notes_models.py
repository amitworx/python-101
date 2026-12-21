"""Pydantic models: what clients send and what they get back."""

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

Title = Annotated[str, Field(min_length=1, max_length=120)]
Body = Annotated[str, Field(max_length=10_000)]


def _tidy_tags(tags: list[str]) -> list[str]:
    return sorted({t.strip().lower() for t in tags if t.strip()})


Tags = Annotated[
    list[Annotated[str, Field(max_length=30)]],
    Field(max_length=10),
    AfterValidator(_tidy_tags),
]


class NoteIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: Title
    body: Body = ""
    tags: Tags = []


class NoteUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: Title | None = None
    body: Body | None = None
    tags: Tags | None = None


class Note(BaseModel):
    id: int
    title: str
    body: str
    tags: list[str]
    created_at: datetime
    updated_at: datetime


class NotePage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[Note]
