"""Exercise 10.2: a traffic light enum that knows what comes next."""

from enum import StrEnum, auto


class Light(StrEnum):
    RED = auto()
    GREEN = auto()
    AMBER = auto()

    def next(self) -> Light:
        members = list(Light)
        return members[(members.index(self) + 1) % len(members)]

    @property
    def seconds(self) -> int:
        return {Light.RED: 30, Light.GREEN: 25, Light.AMBER: 5}[self]


def cycle_length() -> int:
    return sum(light.seconds for light in Light)


if __name__ == "__main__":
    light = Light.RED
    for _ in range(4):
        print(f"{light:<6} {light.seconds}s")
        light = light.next()
    print("full cycle:", cycle_length(), "seconds")
