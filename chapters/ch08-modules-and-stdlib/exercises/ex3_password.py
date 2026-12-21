"""Exercise 8.3: a strong random password using secrets, not random."""

import secrets
import string


def make_password(length: int = 16) -> str:
    if length < 8:
        raise ValueError("use at least 8 characters")
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*-_"
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        if (
            any(c.islower() for c in password)
            and any(c.isupper() for c in password)
            and any(c.isdigit() for c in password)
        ):
            return password
