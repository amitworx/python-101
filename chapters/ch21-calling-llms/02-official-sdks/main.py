"""Chapter 21.2: calling LLMs with the official SDKs.

Run it:
    uv run chapters/ch21-calling-llms/02-official-sdks/main.py
It uses Claude if ANTHROPIC_API_KEY is set, OpenAI if OPENAI_API_KEY is set,
and a local echo model otherwise.
"""

import os

from chat_models import ChatModel, ClaudeChat, Conversation, EchoChat, OpenAIChat


def pick_model() -> ChatModel:
    if os.environ.get("ANTHROPIC_API_KEY"):
        return ClaudeChat()
    if os.environ.get("OPENAI_API_KEY"):
        return OpenAIChat()
    print("(no API key found: using the local echo model)\n")
    return EchoChat()


def main() -> None:
    chat = Conversation(
        pick_model(),
        system="You are a friendly Python tutor. Answer in at most two sentences.",
    )
    print("Q: My name is Asha and I'm learning about generators.")
    print("A:", chat.ask("My name is Asha and I'm learning about generators."))
    print("Q: What's my name, and what am I learning?")
    print("A:", chat.ask("What's my name, and what am I learning?"))
    print(
        f"\n{len(chat.history)} messages in the history, all sent with the last request"
    )


if __name__ == "__main__":
    main()
