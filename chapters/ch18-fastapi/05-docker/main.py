"""Chapter 18.5: a small FastAPI app that runs inside a Docker container.

Build and run it (from this folder):
    docker build -t hello-api .
    docker run --rm -p 8000:8000 -e GREETING=Namaste hello-api
"""

import os
import platform

from fastapi import FastAPI

app = FastAPI(title="Hello API")


@app.get("/")
def hello(name: str = "world") -> dict[str, str]:
    greeting = os.environ.get("GREETING", "Hello")
    return {"message": f"{greeting}, {name}!"}


@app.get("/health")
def health() -> dict[str, str]:
    """For Docker's HEALTHCHECK and for load balancers: cheap and always available."""
    return {"status": "ok", "python": platform.python_version()}
