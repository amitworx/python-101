"""Chapter 7.4: exception groups and except*.

When several independent things can fail at once (validating every field of a
form, or running many tasks together) you may want to report ALL the errors,
not just the first.

Run it:
    uv run chapters/ch07-errors-and-debugging/04-exception-groups/main.py
"""


class FieldError(ValueError):
    def __init__(self, field: str, message: str) -> None:
        self.field = field
        super().__init__(f"{field}: {message}")


def validate_signup(form: dict[str, str]) -> None:
    """Check every field, then raise all problems together."""
    errors: list[Exception] = []
    if len(form.get("username", "")) < 3:
        errors.append(FieldError("username", "must be at least 3 characters"))
    if "@" not in form.get("email", ""):
        errors.append(FieldError("email", "must contain @"))
    age = form.get("age", "")
    if not age.isdigit():
        errors.append(TypeError(f"age: {age!r} is not a whole number"))
    elif int(age) < 13:
        errors.append(FieldError("age", "must be 13 or older"))
    if errors:
        raise ExceptionGroup("signup form has errors", errors)


def check(form: dict[str, str]) -> list[str]:
    """except* handles each KIND of error in the group separately."""
    messages: list[str] = []
    try:
        validate_signup(form)
    except* FieldError as group:
        messages += [f"fix {e.field}: {e}" for e in group.exceptions]
    except* TypeError as group:
        messages += [f"type problem: {e}" for e in group.exceptions]
    return messages or ["all good"]


def main() -> None:
    print(check({"username": "amit", "email": "a@b.com", "age": "30"}))
    for line in check({"username": "am", "email": "nope", "age": "ten"}):
        print(line)


if __name__ == "__main__":
    main()
