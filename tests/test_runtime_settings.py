from src.runtime_settings import load_runtime_settings, parse_bool_env


def test_parse_bool_env_defaults():
    assert parse_bool_env("NOT_SET_BOOL", True) is True
    assert parse_bool_env("NOT_SET_BOOL", False) is False


def test_load_runtime_settings_demo_mode(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("ALLOW_LIVE_RUNS", "false")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    settings = load_runtime_settings()
    assert settings.demo_mode is True
    assert settings.allow_live_runs is False
    assert settings.env_api_key_present is False


def test_load_runtime_settings_key_presence(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    settings = load_runtime_settings()
    assert settings.env_api_key_present is True
