"""Chapter 10.2: Enum and StrEnum — a fixed set of named choices.

Run it:
    uv run chapters/ch10-data-modelling/02-enums/main.py
"""

from enum import Enum, IntEnum, StrEnum, auto


class OrderStatus(StrEnum):
    PENDING = auto()  # auto() in a StrEnum gives the lower-case name: "pending"
    PAID = auto()
    SHIPPED = auto()
    DELIVERED = auto()
    CANCELLED = auto()


class Priority(IntEnum):
    LOW = 1
    NORMAL = 2
    HIGH = 3


class Planet(Enum):
    MERCURY = (3.303e23, 2.4397e6)
    EARTH = (5.976e24, 6.37814e6)

    def __init__(self, mass: float, radius: float) -> None:
        self.mass = mass
        self.radius = radius

    @property
    def surface_gravity(self) -> float:
        return 6.673e-11 * self.mass / self.radius**2


NEXT_STATUS = {
    OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
    OrderStatus.PAID: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
    OrderStatus.SHIPPED: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


def advance(current: OrderStatus, new: OrderStatus) -> OrderStatus:
    if new not in NEXT_STATUS[current]:
        raise ValueError(f"can't go from {current} to {new}")
    return new


def label(status: OrderStatus) -> str:
    match status:
        case OrderStatus.DELIVERED:
            return "✅ delivered"
        case OrderStatus.CANCELLED:
            return "❌ cancelled"
        case _:
            return f"⏳ {status}"


def main() -> None:
    status = OrderStatus.PENDING
    print(status, repr(status), status == "pending")
    print(OrderStatus("shipped"), [s.value for s in OrderStatus])
    status = advance(status, OrderStatus.PAID)
    print(label(status), "|", label(OrderStatus.DELIVERED))
    try:
        advance(OrderStatus.DELIVERED, OrderStatus.PENDING)
    except ValueError as error:
        print("ValueError:", error)
    try:
        OrderStatus("lost")
    except ValueError as error:
        print("ValueError:", error)
    print(sorted([Priority.HIGH, Priority.LOW]), Priority.HIGH > Priority.NORMAL)
    print(f"Earth gravity: {Planet.EARTH.surface_gravity:.2f} m/s²")


if __name__ == "__main__":
    main()
