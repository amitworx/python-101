"""Exercise 10.4: a signup form model with a cross-field check."""

from typing import Self

from pydantic import BaseModel, EmailStr, Field, SecretStr, model_validator


class Signup(BaseModel):
    username: str = Field(pattern=r"^[a-z][a-z0-9_]{2,19}$")
    email: EmailStr
    password: SecretStr = Field(min_length=10)
    confirm_password: SecretStr

    @model_validator(mode="after")
    def passwords_match(self) -> Self:
        if self.password.get_secret_value() != self.confirm_password.get_secret_value():
            raise ValueError("passwords do not match")
        return self


if __name__ == "__main__":
    form = Signup(
        username="asha_r",
        email="asha@example.com",
        password="correct horse",
        confirm_password="correct horse",
    )
    print(form)  # SecretStr hides the passwords
