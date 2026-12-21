import logging

import httpx
import pytest
from main import MissingSettingError, RedactingFilter, Settings, make_client, mask

KEY = "sk-test-0000000000abcd"


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for name in ("EXAMPLE_API_KEY", "EXAMPLE_BASE_URL", "EXAMPLE_TIMEOUT"):
        monkeypatch.delenv(name, raising=False)


def test_missing_key_is_a_clear_error():
    with pytest.raises(MissingSettingError, match="Copy .env.example"):
        Settings.from_env()


def test_reads_env_file(tmp_path):
    env = tmp_path / ".env"
    env.write_text(f"EXAMPLE_API_KEY={KEY}\nEXAMPLE_TIMEOUT=3\n")
    s = Settings.from_env(env)
    assert s.api_key == KEY and s.timeout == 3.0
    assert KEY not in repr(s)


def test_real_env_wins_over_file(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("EXAMPLE_API_KEY=from-file\n")
    monkeypatch.setenv("EXAMPLE_API_KEY", "from-environment")
    assert Settings.from_env(env).api_key == "from-environment"


def test_mask():
    assert mask(KEY) == "sk-...abcd" and mask("short") == "***"


def test_redacting_filter(caplog):
    log = logging.getLogger("test-redact")
    log.addFilter(RedactingFilter(KEY))
    with caplog.at_level(logging.INFO):
        log.info("key=%s", KEY)
    assert KEY not in caplog.text and "sk-...abcd" in caplog.text


def test_bearer_header():
    seen = []
    transport = httpx.MockTransport(lambda r: seen.append(r) or httpx.Response(200))
    with make_client(Settings(api_key=KEY), transport) as client:
        client.get("/x")
    assert seen[0].headers["authorization"] == f"Bearer {KEY}"
