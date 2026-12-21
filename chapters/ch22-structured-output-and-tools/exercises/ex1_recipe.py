"""Exercise 1: extract a recipe as structured data, then scale it in plain Python."""

from decimal import Decimal

import anthropic
from pydantic import BaseModel, Field

MODEL = "claude-opus-5-5"


class Ingredient(BaseModel):
    name: str
    quantity: Decimal | None = Field(default=None, description="Null for 'to taste'")
    unit: str = Field(default="", description="g, ml, cup, tsp... or empty for a count")


class Recipe(BaseModel):
    name: str
    servings: int = Field(gt=0)
    minutes: int = Field(gt=0, description="Total time")
    ingredients: list[Ingredient]
    steps: list[str]


def extract_recipe(client: anthropic.Anthropic, text: str) -> Recipe:
    response = client.messages.parse(
        model=MODEL,
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": f"Extract the recipe.\n<recipe>\n{text}\n</recipe>",
            }
        ],
        output_format=Recipe,
    )
    if response.parsed_output is None:
        raise ValueError(f"No recipe extracted ({response.stop_reason})")
    return response.parsed_output


def tidy(amount: Decimal) -> Decimal:
    """300.000 -> 300 and 1.50 -> 1.5 (plain normalize() would turn 300 into 3E+2)."""
    return (
        amount.quantize(Decimal(1))
        if amount == amount.to_integral()
        else amount.normalize()
    )


def scale(recipe: Recipe, servings: int) -> Recipe:
    """Arithmetic is Python's job, not the model's: exact and free."""
    factor = Decimal(servings) / recipe.servings
    ingredients = [
        i.model_copy(
            update={
                "quantity": None if i.quantity is None else tidy(i.quantity * factor)
            }
        )
        for i in recipe.ingredients
    ]
    return recipe.model_copy(update={"servings": servings, "ingredients": ingredients})
