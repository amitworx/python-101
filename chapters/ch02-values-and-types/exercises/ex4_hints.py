"""Exercise 2.4: the function from the exercise, with type hints added."""


def full_name(first: str, last: str, middle: str | None = None) -> str:
    if middle:
        return f"{first} {middle} {last}"
    return f"{first} {last}"


def age_next_year(age: int) -> int:
    return age + 1


if __name__ == "__main__":
    print(full_name("Ada", "Lovelace"))
    print(full_name("John", "Kennedy", "Fitzgerald"))
    print(age_next_year(29))
