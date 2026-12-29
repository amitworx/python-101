"""Chapter 24.5: serving AI features with FastAPI: a summary endpoint and a streaming chat.

Run it (set ANTHROPIC_API_KEY, and AI_API_KEY for the key your callers must send):
    uv run fastapi dev chapters/ch24-local-models-agents-integration/05-serving-with-fastapi/ai_api.py
"""

import asyncio
import json
import logging
import os
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Annotated, Protocol

import anthropic
from fastapi import Depends, FastAPI, HTTPException, Request, Security
from fastapi.responses import StreamingResponse
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

MODEL = "claude-opus-5-6"
log = logging.getLogger("ai_api")


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int
    output_tokens: int


class TextModel(Protocol):
    async def complete(
        self, system: str, prompt: str, max_tokens: int
    ) -> Completion: ...

    def stream(
        self, system: str, prompt: str, max_tokens: int
    ) -> AsyncIterator[str]: ...


class ClaudeModel:
    def __init__(self, client: anthropic.AsyncAnthropic) -> None:
        self.client = client

    async def complete(self, system: str, prompt: str, max_tokens: int) -> Completion:
        response = await self.client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(b.text for b in response.content if b.type == "text")
        return Completion(
            text.strip(), response.usage.input_tokens, response.usage.output_tokens
        )

    async def stream(
        self, system: str, prompt: str, max_tokens: int
    ) -> AsyncIterator[str]:
        async with self.client.messages.stream(
            model=MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            async for text in stream.text_stream:
                yield text


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # one client, and one limit on simultaneous model calls, for the whole server
    app.state.claude = anthropic.AsyncAnthropic(timeout=60, max_retries=2)
    app.state.slots = asyncio.Semaphore(int(os.environ.get("AI_MAX_CONCURRENT", "4")))
    yield
    await app.state.claude.close()


app = FastAPI(title="AI helper API", lifespan=lifespan)


def get_model(request: Request) -> TextModel:
    return ClaudeModel(request.app.state.claude)


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_key(key: Annotated[str | None, Security(api_key_header)]) -> None:
    expected = os.environ.get("AI_API_KEY", "")
    if (
        not expected
        or not key
        or not secrets.compare_digest(key.encode(), expected.encode())
    ):
        raise HTTPException(401, "Missing or wrong X-API-Key")


Model = Annotated[TextModel, Depends(get_model)]


class SummariseIn(BaseModel):
    text: str = Field(min_length=20, max_length=20_000)  # limits protect your bill
    words: int = Field(default=60, ge=10, le=300)


class SummariseOut(BaseModel):
    summary: str
    input_tokens: int
    output_tokens: int


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4_000)


SUMMARY_SYSTEM = (
    "You summarise texts for busy readers. Reply with the summary only, no preamble."
)
CHAT_SYSTEM = "You are a friendly Python tutor for beginners. Keep answers short and give one example."


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/summarise", dependencies=[Depends(require_key)])
async def summarise(body: SummariseIn, model: Model, request: Request) -> SummariseOut:
    prompt = f"Summarise in at most {body.words} words:\n<text>\n{body.text}\n</text>"
    try:
        async with request.app.state.slots:  # wait for a free slot
            result = await model.complete(
                SUMMARY_SYSTEM, prompt, max_tokens=2048 + body.words * 3
            )
    except anthropic.RateLimitError:
        raise HTTPException(
            503, "The AI service is busy. Try again in a minute."
        ) from None
    except anthropic.APIError as exc:
        log.warning("model call failed: %s", exc)
        raise HTTPException(502, "The AI service failed. Try again later.") from None
    log.info("summarise: %d in, %d out", result.input_tokens, result.output_tokens)
    return SummariseOut(
        summary=result.text,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
    )


def sse(event: str, data: dict[str, str]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.post("/chat", dependencies=[Depends(require_key)])
async def chat(body: ChatIn, model: Model, request: Request) -> StreamingResponse:
    async def events() -> AsyncIterator[str]:
        async with request.app.state.slots:
            try:
                async for piece in model.stream(
                    CHAT_SYSTEM, body.message, max_tokens=1024
                ):
                    yield sse("text", {"text": piece})
            except anthropic.APIError:
                # the status line has already been sent, so report errors as an event
                yield sse(
                    "error",
                    {"message": "The AI service failed part-way. Please try again."},
                )
                return
        yield sse("done", {})

    return StreamingResponse(events(), media_type="text/event-stream")
