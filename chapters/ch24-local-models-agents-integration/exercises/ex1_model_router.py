"""Exercise 1: route each request to a local or a cloud model."""

from dataclasses import dataclass
from typing import Literal

Where = Literal["local", "cloud"]


@dataclass(frozen=True)
class Request:
    text: str
    personal_data: bool = False  # names, phone numbers, health, money...
    needs_best_quality: bool = False


def choose(
    request: Request, *, local_available: bool, local_context_chars: int = 24_000
) -> Where:
    """Private data stays on this computer; hard or very long jobs go to the cloud."""
    if request.personal_data:
        if not local_available:
            raise RuntimeError(
                "Personal data must stay local, and the local model isn't running."
            )
        return "local"
    if (
        not local_available
        or request.needs_best_quality
        or len(request.text) > local_context_chars
    ):
        return "cloud"
    return "local"
