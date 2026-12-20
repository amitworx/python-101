"""Exercise 5.2: a function that builds greeting functions (a closure)."""

from collections.abc import Callable


def make_greeter(greeting: str, punctuation: str = "!") -> Callable[[str], str]:
    def greet(name: str) -> str:
        return f"{greeting}, {name}{punctuation}"

    return greet


if __name__ == "__main__":
    namaste = make_greeter("Namaste")
    print(namaste("Amit"))
