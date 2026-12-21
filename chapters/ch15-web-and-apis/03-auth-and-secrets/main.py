"""Chapter 15.3: API keys — keep them out of your code, your logs and Git.

Run it:
    uv run chapters/ch15-web-and-apis/03-auth-and-secrets/main.py
"""

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

import httpx
from dotenv import load_dotenv

HERE = Path(__file__).parent


class MissingSettingError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    api_key: str = field(repr=False)  # never shown by print() or repr()
    base_url: str = "https://api.example.com"
    timeout: float = 10.0

    @classmethod
    def from_env(cls, env_file: Path | None = None) -> Settings:
        if env_file is not None:
            load_dotenv(env_file, override=False)  # real environment variables win
        key = os.environ.get("EXAMPLE_API_KEY", "").strip()
        if not key:
            raise MissingSettingError(
                "EXAMPLE_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        return cls(
            api_key=key,
            base_url=os.environ.get("EXAMPLE_BASE_URL", cls.base_url),
            timeout=float(os.environ.get("EXAMPLE_TIMEOUT", cls.timeout)),
        )


def mask(secret: str) -> str:
    """Show just enough to recognise a key: sk-...wxyz."""
    return f"{secret[:3]}...{secret[-4:]}" if len(secret) > 10 else "***"


class RedactingFilter(logging.Filter):
    """Replace any known secret in log messages, just in case."""

    def __init__(self, *secrets: str) -> None:
        super().__init__()
        self.secrets = [s for s in secrets if s]

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        for secret in self.secrets:
            message = message.replace(secret, mask(secret))
        record.msg, record.args = message, None
        return True


def make_client(
    settings: Settings, transport: httpx.BaseTransport | None = None
) -> httpx.Client:
    return httpx.Client(
        base_url=settings.base_url,
        headers={"Authorization": f"Bearer {settings.api_key}"},
        timeout=settings.timeout,
        transport=transport,
    )


def main() -> None:
    os.environ.setdefault("EXAMPLE_API_KEY", "sk-demo-1234567890abcdwxyz")  # demo only!
    settings = Settings.from_env(HERE / ".env")
    print(settings)
    print("key:", mask(settings.api_key))

    log = logging.getLogger("demo")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    log.addFilter(RedactingFilter(settings.api_key))
    log.info("calling API with key %s", settings.api_key)  # oops — but it's redacted

    def handler(request: httpx.Request) -> httpx.Response:
        ok = request.headers["Authorization"] == f"Bearer {settings.api_key}"
        return httpx.Response(200 if ok else 401, json={"authorised": ok})

    with make_client(settings, httpx.MockTransport(handler)) as client:
        print(client.get("/me").json())


if __name__ == "__main__":
    main()
