"""Exercise 3: when structured outputs aren't available, send validation errors back and retry."""

import anthropic
from pydantic import BaseModel, ValidationError

MODEL = "claude-opus-5-5"


def ask_for_model[T: BaseModel](
    client: anthropic.Anthropic, prompt: str, model: type[T], *, attempts: int = 3
) -> T:
    messages: list[dict[str, str]] = [{"role": "user", "content": prompt}]
    errors = ""
    for _ in range(attempts):
        response = client.messages.create(
            model=MODEL, max_tokens=2048, messages=messages
        )
        text = "".join(b.text for b in response.content if b.type == "text")
        try:
            return model.model_validate_json(text)
        except ValidationError as exc:
            errors = "\n".join(
                f"- {'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()
            )
            messages += [
                {"role": "assistant", "content": text},
                {
                    "role": "user",
                    "content": f"That JSON has problems:\n{errors}\nReply with corrected JSON only.",
                },
            ]
    raise ValueError(
        f"No valid answer after {attempts} attempts. Last problems:\n{errors}"
    )
