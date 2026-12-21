from check_secrets import find_secrets, main

FAKE_KEY = "sk-ant-" + "a1B2" * 10  # built at runtime so this file has no key in it


def test_finds_keys():
    text = f'API_KEY = "{FAKE_KEY}"\nprint("hello")\n'
    assert find_secrets(text) == [(1, "Anthropic API key")]


def test_allow_marker():
    assert find_secrets(f"example = '{FAKE_KEY}'  # pragma: allowlist secret") == []


def test_private_key_and_clean_text():
    assert find_secrets("-----BEGIN OPENSSH PRIVATE KEY-----") == [(1, "Private key")]
    assert find_secrets("nothing to see here\nsk-short") == []


def test_main_exit_codes(tmp_path, capsys):
    good = tmp_path / "good.py"
    good.write_text("x = 1\n")
    bad = tmp_path / "bad.env"
    bad.write_text(f"ANTHROPIC_API_KEY={FAKE_KEY}\n")
    assert main([str(good)]) == 0
    assert main([str(good), str(bad)]) == 1
    assert "bad.env:1: possible Anthropic API key" in capsys.readouterr().out
