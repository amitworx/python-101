"""Exercise 19.1: time three ways of building a long string."""

import io
import timeit


def with_plus(n: int) -> str:
    text = ""
    for i in range(n):
        text += f"line {i}\n"
    return text


def with_join(n: int) -> str:
    return "".join(f"line {i}\n" for i in range(n))


def with_stringio(n: int) -> str:
    buffer = io.StringIO()
    for i in range(n):
        buffer.write(f"line {i}\n")
    return buffer.getvalue()


def compare(n: int = 10_000, repeat: int = 5, number: int = 20) -> dict[str, float]:
    """Best seconds per call for each method."""
    return {
        func.__name__: min(
            timeit.repeat(lambda f=func: f(n), repeat=repeat, number=number)
        )
        / number  # type: ignore[misc]
        for func in (with_plus, with_join, with_stringio)
    }


if __name__ == "__main__":
    for name, seconds in compare().items():
        print(f"{name:<15}{seconds * 1e3:6.2f} ms")
