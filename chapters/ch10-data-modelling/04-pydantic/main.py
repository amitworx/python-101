"""Chapter 10.4: Pydantic models — validated data from the outside world.

Run it:
    uv run chapters/ch10-data-modelling/04-pydantic/main.py
"""

from datetime import date
from decimal import Decimal
from enum import StrEnum

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    ValidationError,
    field_validator,
)


class Plan(StrEnum):
    FREE = "free"
    PRO = "pro"


class Address(BaseModel):
    city: str
    pin_code: str = Field(pattern=r"^[1-9]\d{5}$")


class Customer(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    age: int = Field(ge=13, le=120)
    plan: Plan = Plan.FREE
    joined: date
    credit: Decimal = Decimal("0")
    address: Address | None = None
    tags: list[str] = []

    @field_validator("name")
    @classmethod
    def tidy_name(cls, value: str) -> str:
        return " ".join(value.split()).title()


RAW_JSON = """{
  "name": "  asha   rao ", "email": "Asha@Example.com", "age": "29",
  "plan": "pro", "joined": "2026-03-01", "credit": "150.50",
  "address": {"city": "Jaipur", "pin_code": "302001"}, "tags": ["beta"]
}"""


def main() -> None:
    customer = Customer.model_validate_json(RAW_JSON)
    print(repr(customer))
    print(
        customer.age + 1,
        customer.joined.year,
        customer.credit * 2,
        customer.plan is Plan.PRO,
    )
    print(customer.model_dump_json(exclude_none=True))

    try:
        Customer(
            name="A",
            email="nope",
            age=7,
            joined="yesterday",
            address={"city": "X", "pin_code": "012"},
        )
    except ValidationError as error:
        print(f"{error.error_count()} problems:")
        for problem in error.errors():
            where = ".".join(str(part) for part in problem["loc"])
            print(f"  {where}: {problem['msg']}")

    print(list(Customer.model_json_schema()["properties"])[:5])


if __name__ == "__main__":
    main()
