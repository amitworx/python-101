"""Exercise 2: a calculator tool, so the model never has to do arithmetic in its head.

Never use eval() on text from a model: it would run any Python at all. Walk the syntax tree
(the standard library's ast module) and allow only numbers and arithmetic.
"""

import ast
import operator
from collections.abc import Callable
from decimal import Decimal, InvalidOperation

from anthropic import beta_tool

OPERATORS: dict[type[ast.AST], Callable[..., Decimal]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def evaluate(expression: str) -> Decimal:
    def walk(node: ast.AST) -> Decimal:
        match node:
            case ast.Expression(body=body):
                return walk(body)
            case ast.Constant(value=int() | float() as value) if not isinstance(
                value, bool
            ):
                return Decimal(str(value))
            case ast.BinOp(left=left, op=op, right=right) if type(op) in OPERATORS:
                if isinstance(op, ast.Pow) and abs(walk(right)) > 100:
                    raise ValueError("exponent too large")
                return OPERATORS[type(op)](walk(left), walk(right))
            case ast.UnaryOp(op=ast.USub() as op, operand=operand):
                return OPERATORS[type(op)](walk(operand))
            case _:
                raise ValueError(f"not allowed: {ast.unparse(node)!r}")

    try:
        return walk(ast.parse(expression.replace(",", ""), mode="eval"))
    except SyntaxError:
        raise ValueError(f"not an arithmetic expression: {expression!r}") from None
    except ZeroDivisionError, InvalidOperation:
        raise ValueError("division by zero") from None


@beta_tool
def calculate(expression: str) -> str:
    """Work out an arithmetic expression exactly. Use this for every calculation.

    Args:
        expression: Numbers with + - * / % ** and brackets, such as (1499 + 299) * 1.18
    """
    try:
        return f"{expression} = {evaluate(expression)}"
    except ValueError as exc:
        return f"Error: {exc}"
