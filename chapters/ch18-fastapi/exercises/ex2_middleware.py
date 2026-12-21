"""Exercise 18.2: middleware.

Add middleware that gives every response an X-Request-ID header (reuse the
client's one if it sent one, otherwise make a new UUID) and an
X-Process-Time-ms header with how long the request took.
"""

import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response

app = FastAPI()


@app.middleware("http")
async def request_id_and_timing(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    start = time.perf_counter()
    response = await call_next(request)  # the route runs here
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time-ms"] = (
        f"{(time.perf_counter() - start) * 1000:.1f}"
    )
    return response


@app.get("/ping")
def ping() -> dict[str, str]:
    return {"reply": "pong"}
