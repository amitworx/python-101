"""Chapter 9.3: inheritance versus composition.

Run it:
    uv run chapters/ch09-oop/03-inheritance-vs-composition/main.py
"""

from abc import ABC, abstractmethod


# --- Inheritance: "is a" -----------------------------------------------------
class Notifier(ABC):
    """Every notifier can send a message; subclasses decide how."""

    def __init__(self, recipient: str) -> None:
        self.recipient = recipient

    @abstractmethod
    def send(self, message: str) -> str: ...

    def send_all(self, messages: list[str]) -> list[str]:
        return [self.send(m) for m in messages]


class EmailNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"email to {self.recipient}: {message}"


class SmsNotifier(Notifier):
    MAX_LENGTH = 160

    def send(self, message: str) -> str:
        short = (
            message
            if len(message) <= self.MAX_LENGTH
            else message[: self.MAX_LENGTH - 1] + "…"
        )
        return f"sms to {self.recipient}: {short}"


class LoudEmailNotifier(EmailNotifier):
    def send(self, message: str) -> str:
        return super().send(message.upper())  # reuse the parent's version


# --- Composition: "has a" ----------------------------------------------------
class Engine:
    def __init__(self, horsepower: int) -> None:
        self.horsepower = horsepower
        self.running = False

    def start(self) -> str:
        self.running = True
        return f"{self.horsepower} hp engine started"


class GPS:
    def route(self, destination: str) -> str:
        return f"route to {destination} ready"


class Car:
    """A car HAS an engine and a GPS; it is not a kind of engine."""

    def __init__(self, model: str, engine: Engine, gps: GPS | None = None) -> None:
        self.model = model
        self.engine = engine
        self.gps = gps

    def drive_to(self, destination: str) -> list[str]:
        steps = [self.engine.start()]
        if self.gps:
            steps.append(self.gps.route(destination))
        steps.append(f"{self.model} driving to {destination}")
        return steps


def alert_everyone(notifiers: list[Notifier], message: str) -> list[str]:
    """Polymorphism: one call, each object responds its own way."""
    return [n.send(message) for n in notifiers]


def main() -> None:
    notifiers = [
        EmailNotifier("asha@example.com"),
        SmsNotifier("+91 98765 43210"),
        LoudEmailNotifier("ravi@example.com"),
    ]
    for line in alert_everyone(notifiers, "Server restarted"):
        print(line)
    print(isinstance(notifiers[2], EmailNotifier), isinstance(notifiers[2], Notifier))
    print(LoudEmailNotifier.__mro__[1].__name__)
    try:
        Notifier("x")  # type: ignore[abstract]
    except TypeError as error:
        print("TypeError:", error)
    for step in Car("Nexon EV", Engine(143), GPS()).drive_to("Jaipur"):
        print(step)


if __name__ == "__main__":
    main()
