"""Exercise 4.2: turn {student: house} into {house: [students]}."""


def invert(mapping: dict[str, str]) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for key, value in mapping.items():
        result.setdefault(value, []).append(key)
    return result


if __name__ == "__main__":
    print(invert({"Asha": "Red", "Ravi": "Blue", "Meera": "Red"}))
