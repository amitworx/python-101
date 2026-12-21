"""Chapter 22.3: the tool loop: a model that keeps calling tools until the job is done.

Run it (works without an API key; set ANTHROPIC_API_KEY to call Claude):
    uv run chapters/ch22-structured-output-and-tools/03-tool-loop/expense_agent.py
"""

import json
import os
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any, Literal

import anthropic
from anthropic import beta_tool
from anthropic.lib.tools import BetaFunctionTool

MODEL = "claude-opus-5-5"
Category = Literal["food", "travel", "books", "bills", "other"]


@dataclass(frozen=True)
class Expense:
    day: date
    amount: Decimal
    category: str
    note: str


@dataclass
class ExpenseBook:
    """The 'real world' the tools act on. A real app would use a database (Chapter 17)."""

    expenses: list[Expense] = field(default_factory=list)

    def add(self, day: date, amount: Decimal, category: str, note: str = "") -> Expense:
        if amount <= 0:
            raise ValueError("amount must be positive")
        expense = Expense(day, amount, category, note)
        self.expenses.append(expense)
        return expense

    def in_month(self, month: str) -> list[Expense]:
        return [e for e in self.expenses if e.day.isoformat().startswith(month)]


def make_tools(book: ExpenseBook, today: date) -> list[BetaFunctionTool[Any]]:
    """Each tool is a small function with type hints and a docstring: @beta_tool turns them into
    schemas, and checks the model's arguments before calling the function."""

    @beta_tool
    def list_expenses(month: str, category: Category | None = None) -> str:
        """List the expenses in a month, optionally only one category.

        Call this before answering any question about past spending.

        Args:
            month: The month as YYYY-MM.
            category: Only list this category; leave out for all.
        """
        rows = [e for e in book.in_month(month) if category in (None, e.category)]
        if not rows:
            return f"No expenses found for {month}."
        return "\n".join(
            f"{e.day} | {e.category} | ₹{e.amount} | {e.note}" for e in rows
        )

    @beta_tool
    def total_by_category(month: str) -> str:
        """Total spending per category for a month, largest first.

        Args:
            month: The month as YYYY-MM.
        """
        totals: defaultdict[str, Decimal] = defaultdict(Decimal)
        for e in book.in_month(month):
            totals[e.category] += e.amount
        if not totals:
            return f"No expenses found for {month}."
        ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
        return json.dumps({cat: str(total) for cat, total in ranked})

    @beta_tool
    def add_expense(
        amount: float, category: Category, note: str = "", day: str = ""
    ) -> str:
        """Record a new expense. Only call this when the user clearly asks to add one.

        Args:
            amount: The amount in rupees.
            category: The kind of spending.
            note: A few words about it.
            day: The date as YYYY-MM-DD; leave out for today.
        """
        when = date.fromisoformat(day) if day else today
        expense = book.add(
            when, Decimal(str(amount)).quantize(Decimal("0.01")), category, note
        )
        return f"Added ₹{expense.amount} ({expense.category}) on {expense.day}."

    return [list_expenses, total_by_category, add_expense]


SIDE_EFFECTS = {"add_expense"}  # tools that change something need the user's OK
SYSTEM = (
    "You help the user track personal expenses in rupees. Today is {today}. "
    "Use the tools to look up real numbers; never guess an amount."
)


class LoopError(Exception):
    pass


@dataclass
class Step:
    """One tool call, kept for logging and for tests."""

    name: str
    args: dict[str, Any]
    result: str
    is_error: bool


def run_agent(
    client: anthropic.Anthropic,
    question: str,
    tools: list[BetaFunctionTool[Any]],
    *,
    today: date,
    confirm: Callable[[str, dict[str, Any]], bool] = lambda name, args: False,
    max_steps: int = 8,
    on_step: Callable[[Step], None] = lambda step: None,
) -> tuple[str, list[Step]]:
    """The manual loop: ask, run whatever tools the model asks for, send results, repeat."""
    by_name = {tool.name: tool for tool in tools}
    messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
    steps: list[Step] = []

    for _ in range(max_steps):
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM.format(today=today),
            tools=[tool.to_dict() for tool in tools],
            messages=messages,
        )
        if response.stop_reason == "end_turn":
            text = "".join(b.text for b in response.content if b.type == "text")
            return text, steps
        if response.stop_reason != "tool_use":
            raise LoopError(f"Stopped early: {response.stop_reason}")

        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            step = run_one(by_name, block.name, block.input, confirm)
            steps.append(step)
            on_step(step)
            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": step.result,
                    "is_error": step.is_error,
                }
            )
        messages.append({"role": "user", "content": results})

    raise LoopError(f"No answer after {max_steps} steps; giving up.")


def run_one(
    by_name: dict[str, BetaFunctionTool[Any]],
    name: str,
    args: dict[str, Any],
    confirm: Callable[[str, dict[str, Any]], bool],
) -> Step:
    tool = by_name.get(name)
    if tool is None:
        return Step(name, args, f"There is no tool called {name!r}.", True)
    if name in SIDE_EFFECTS and not confirm(name, args):
        return Step(name, args, "The user declined this action.", True)
    try:
        return Step(name, args, str(tool.call(args)), False)
    except ValueError as exc:  # bad arguments, or a rule like 'amount must be positive'
        return Step(name, args, f"Error: {exc}", True)


def run_with_tool_runner(
    client: anthropic.Anthropic,
    question: str,
    tools: list[BetaFunctionTool[Any]],
    today: date,
) -> str:
    """The SDK's tool runner (beta) writes the loop for you."""
    # The runner calls every tool without asking, so give it only the read-only ones.
    read_only = [tool for tool in tools if tool.name not in SIDE_EFFECTS]
    runner = client.beta.messages.tool_runner(
        model=MODEL,
        max_tokens=4096,
        system=SYSTEM.format(today=today),
        tools=read_only,
        messages=[{"role": "user", "content": question}],
        max_iterations=8,
    )
    final = runner.until_done()
    return "".join(b.text for b in final.content if b.type == "text")


def sample_book() -> ExpenseBook:
    book = ExpenseBook()
    for day, amount, category, note in [
        ("2026-11-02", "450", "food", "dinner with Ravi"),
        ("2026-11-05", "1299", "books", "Fluent Python"),
        ("2026-11-09", "2350", "travel", "train to Delhi"),
        ("2026-11-12", "180", "food", "chai and samosa"),
        ("2026-11-20", "1800", "bills", "internet"),
        ("2026-11-28", "640", "food", "groceries"),
        ("2026-12-03", "320", "food", "lunch"),
    ]:
        book.add(date.fromisoformat(day), Decimal(amount), category, note)
    return book


def main() -> None:
    today = date(2026, 12, 21)
    book = sample_book()
    tools = make_tools(book, today)
    by_name = {t.name: t for t in tools}
    print("Tools:", ", ".join(by_name))
    print()
    print("Calling the tools directly, as the loop would:")
    print(by_name["total_by_category"].call({"month": "2026-11"}))
    print(by_name["list_expenses"].call({"month": "2026-11", "category": "food"}))
    for args in (
        {"amount": 99, "category": "food", "note": "dosa"},
        {"amount": -5, "category": "food"},
    ):
        step = run_one(by_name, "add_expense", args, confirm=lambda name, args: True)
        print(f"add_expense({args}) -> {step.result}")
    step = run_one(
        by_name, "add_expense", {"amount": 99, "category": "fun"}, lambda n, a: True
    )
    print("bad category ->", step.result.splitlines()[0])

    if os.environ.get("ANTHROPIC_API_KEY"):
        question = "Where did most of my money go in November, and how much did I spend on food?"

        def show(step: Step) -> None:
            print(f"  [tool] {step.name}({step.args}) -> {step.result[:60]}")

        answer, _ = run_agent(
            anthropic.Anthropic(), question, tools, today=today, on_step=show
        )
        print(answer)


if __name__ == "__main__":
    main()
