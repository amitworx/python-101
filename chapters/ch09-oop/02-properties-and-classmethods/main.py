"""Chapter 9.2: properties, class methods and static methods.

Run it:
    uv run chapters/ch09-oop/02-properties-and-classmethods/main.py
"""

from datetime import date


class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius  # goes through the property setter below

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:
        """A computed, read-only attribute."""
        return self._celsius * 9 / 5 + 32

    @classmethod
    def from_fahrenheit(cls, value: float) -> Temperature:
        """An alternative constructor."""
        return cls((value - 32) * 5 / 9)

    @staticmethod
    def is_fever(celsius: float) -> bool:
        """Related to the class, but needs neither the class nor an instance."""
        return celsius >= 38.0

    def __repr__(self) -> str:
        return f"Temperature({self._celsius:.1f})"


class Person:
    def __init__(self, name: str, born: date) -> None:
        self.name = name
        self.born = born

    @property
    def age(self) -> int:
        today = date.today()
        return (
            today.year
            - self.born.year
            - ((today.month, today.day) < (self.born.month, self.born.day))
        )

    @classmethod
    def from_record(cls, record: str) -> Person:
        """'Asha,1995-06-01' -> Person."""
        name, born = record.split(",")
        return cls(name.strip(), date.fromisoformat(born.strip()))


def main() -> None:
    t = Temperature(37.0)
    print(t, t.fahrenheit)
    t.celsius = 39.2
    print(t, "fever?", Temperature.is_fever(t.celsius))
    print(Temperature.from_fahrenheit(212))
    try:
        t.fahrenheit = 100  # type: ignore[misc]
    except AttributeError as error:
        print("AttributeError:", error)
    try:
        Temperature(-300)
    except ValueError as error:
        print("ValueError:", error)
    p = Person.from_record("Asha, 1995-06-01")
    print(p.name, p.born, "age", p.age)


if __name__ == "__main__":
    main()
