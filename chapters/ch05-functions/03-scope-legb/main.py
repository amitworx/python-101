"""Chapter 5.3: scope and the LEGB rule (Local, Enclosing, Global, Built-in).

Run it:
    uv run chapters/ch05-functions/03-scope-legb/main.py
"""

TAX_RATE = 18  # global: readable from any function in this file


def with_tax(price: float) -> float:
    return price * (1 + TAX_RATE / 100)  # reads the global


def shadowing_demo() -> str:
    TAX_RATE = 5  # noqa: N806  a NEW local name; the global is untouched
    return f"inside: {TAX_RATE}"


def make_counter():
    """A closure: the inner function remembers `count` from the enclosing scope."""
    count = 0

    def increment() -> int:
        nonlocal count  # we want to CHANGE the enclosing name, not make a new one
        count += 1
        return count

    return increment


def make_multiplier(factor: float):
    def multiply(x: float) -> float:
        return x * factor  # reads `factor` from the enclosing scope

    return multiply


visits = 0


def record_visit_global() -> int:
    """Works, but global state makes code hard to test; prefer returning values."""
    global visits
    visits += 1
    return visits


def main() -> None:
    print(with_tax(100))
    print(shadowing_demo(), "| outside:", TAX_RATE)
    counter = make_counter()
    print(counter(), counter(), counter())
    other = make_counter()
    print("a separate counter starts again:", other())
    double, triple = make_multiplier(2), make_multiplier(3)
    print(double(10), triple(10))
    print(len("built-in names like len come last in the search"))


if __name__ == "__main__":
    main()
