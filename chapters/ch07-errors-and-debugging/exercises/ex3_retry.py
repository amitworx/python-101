"""Exercise 7.3: call a function again if it fails, up to a limit."""

from collections.abc import Callable


def retry[T](
    func: Callable[[], T],
    attempts: int = 3,
    errors: tuple[type[Exception], ...] = (Exception,),
) -> T:
    last_error: Exception | None = None
    for _ in range(attempts):
        try:
            return func()
        except errors as error:
            last_error = error
    assert last_error is not None
    raise last_error
