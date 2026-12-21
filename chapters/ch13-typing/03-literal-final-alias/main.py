"""Chapter 13.3: Literal, Final, NewType, TypeIs, overload and exhaustive matching.

Run it:
    uv run chapters/ch13-typing/03-literal-final-alias/main.py
"""

from collections.abc import Sequence
from typing import Final, Literal, NewType, TypeIs, assert_never, overload

MAX_TOKENS: Final = 1024  # a constant: mypy flags any reassignment

type Role = Literal["system", "user", "assistant"]
type Level = Literal["debug", "info", "warning", "error"]

UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)


def message(role: Role, content: str) -> dict[str, str]:
    return {"role": role, "content": content}


def level_number(level: Level) -> int:
    match level:
        case "debug":
            return 10
        case "info":
            return 20
        case "warning":
            return 30
        case "error":
            return 40
        case _:
            assert_never(level)  # mypy errors here if a Level is not handled


def cancel_order(user: UserId, order: OrderId) -> str:
    return f"user {user} cancelled order {order}"


def all_strings(values: Sequence[object]) -> TypeIs[Sequence[str]]:
    """A type guard: if it returns True, mypy treats `values` as Sequence[str]."""
    return all(isinstance(v, str) for v in values)


def shout_all(values: Sequence[object]) -> list[str]:
    if all_strings(values):
        return [v.upper() for v in values]  # OK: values is Sequence[str] here
    return []


@overload
def parse(text: str, as_number: Literal[True]) -> float: ...
@overload
def parse(text: str, as_number: Literal[False] = ...) -> str: ...
def parse(text: str, as_number: bool = False) -> float | str:
    return float(text) if as_number else text.strip()


def main() -> None:
    print(message("user", "Hello"), MAX_TOKENS)
    print([level_number(lv) for lv in ("debug", "error")])
    print(cancel_order(UserId(7), OrderId(1001)))
    print(shout_all(["a", "b"]), shout_all(["a", 1]))
    price = parse("19.99", as_number=True)  # mypy knows: float
    label = parse("  sale  ")  # mypy knows: str
    print(price * 2, label.title())


if __name__ == "__main__":
    main()
