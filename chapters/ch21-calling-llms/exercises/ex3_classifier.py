"""Exercise 21.3: a support-ticket classifier that checks the model's answer."""

from collections.abc import Callable

LABELS = ("billing", "delivery", "technical", "other")

PROMPT = """Classify the customer message into exactly one category: {labels}.
Reply with the category name only, in lower case.

<message>
{message}
</message>"""


def classify(ask: Callable[[str], str], message: str, retries: int = 1) -> str:
    """`ask` sends a prompt and returns the reply. Never trust free text: check it."""
    prompt = PROMPT.format(labels=", ".join(LABELS), message=message)
    for _ in range(retries + 1):
        answer = ask(prompt).strip().strip(".").lower()
        if answer in LABELS:
            return answer
        prompt += f"\n\nYour previous reply '{answer}' was not one of: {', '.join(LABELS)}. Reply with one of them only."
    return "other"  # a safe default instead of a crash
