"""Exercise 11.5: honour a server's Retry-After hint before falling back to backoff."""

import importlib.util
from pathlib import Path

_path = Path(__file__).parents[1] / "06-project-retry-decorator" / "retry.py"
_spec = importlib.util.spec_from_file_location("retry_project", _path)
retry_project = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(retry_project)


class RateLimited(retry_project.TemporaryError):
    """Like HTTP 429: the server says how long to wait."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class PolitePolicy(retry_project.RetryPolicy):
    def wait_for(self, attempt: int, error: BaseException) -> float:
        hint = getattr(error, "retry_after", None)
        if hint is not None:
            return min(float(hint), self.max_delay)
        return self.delay(attempt)


def polite_retry(policy: PolitePolicy):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(1, policy.attempts + 1):
                try:
                    return func(*args, **kwargs)
                except policy.retry_on as error:
                    if attempt == policy.attempts:
                        raise
                    policy.sleep(policy.wait_for(attempt, error))
            raise AssertionError("unreachable")

        return wrapper

    return decorator


if __name__ == "__main__":
    calls = iter([RateLimited("slow down", retry_after=2), RateLimited("again"), "ok"])

    def api():
        result = next(calls)
        if isinstance(result, Exception):
            raise result
        return result

    waits: list[float] = []
    policy = PolitePolicy(base_delay=1, jitter=0, sleep=waits.append)
    print(polite_retry(policy)(api)(), waits)
