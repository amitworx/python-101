"""Exercise 13.3: Literal types and exhaustive matching."""

from typing import Literal, assert_never

type HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


def is_safe(method: HttpMethod) -> bool:
    """Safe methods don't change anything on the server."""
    match method:
        case "GET":
            return True
        case "POST" | "PUT" | "PATCH" | "DELETE":
            return False
        case _:
            assert_never(method)


def is_idempotent(method: HttpMethod) -> bool:
    """Repeating an idempotent request has the same effect as doing it once."""
    return method != "POST" and method != "PATCH"


if __name__ == "__main__":
    for m in ("GET", "POST", "PUT", "PATCH", "DELETE"):
        print(f"{m:<7} safe={is_safe(m)!s:<5} idempotent={is_idempotent(m)}")
