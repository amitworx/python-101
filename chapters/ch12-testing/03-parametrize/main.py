"""Chapter 12.3: a password checker — many inputs, one rule each.

Run it:
    uv run chapters/ch12-testing/03-parametrize/main.py
"""

import string

COMMON = {"password", "123456", "qwerty", "letmein", "iloveyou"}


def password_problems(password: str) -> list[str]:
    problems = []
    if len(password) < 10:
        problems.append("at least 10 characters")
    if not any(c.isupper() for c in password):
        problems.append("an upper-case letter")
    if not any(c.islower() for c in password):
        problems.append("a lower-case letter")
    if not any(c.isdigit() for c in password):
        problems.append("a digit")
    if not any(c in string.punctuation for c in password):
        problems.append("a symbol")
    if password.lower().rstrip(string.digits + string.punctuation) in COMMON:
        problems.append("not a common password")
    return problems


def is_strong(password: str) -> bool:
    return not password_problems(password)


def main() -> None:
    for pw in ["hello", "Password123!", "Jaipur#Pink2026"]:
        problems = password_problems(pw)
        print(
            f"{pw!r:<18} {'strong' if not problems else 'needs: ' + ', '.join(problems)}"
        )


if __name__ == "__main__":
    main()
