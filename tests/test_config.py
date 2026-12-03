from __future__ import annotations

import pytest

import summarizer.config as config_module
from summarizer.config import load_settings


@pytest.fixture(autouse=True)
def _disable_dotenv(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config_module, "load_dotenv", lambda: None)


def test_load_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "OLLAMA_HOST",
        "OLLAMA_MODEL",
        "REQUEST_TIMEOUT",
        "MAX_CHARS",
        "TEMPERATURE",
        "NUM_PREDICT",
        "OLLAMA_API_KEY",
        "OLLAMA_REQUIRE_AUTH",
        "LOG_LEVEL",
        "LOG_FILE",
        "VERBOSE",
    ):
        monkeypatch.delenv(key, raising=False)

    settings = load_settings()

    assert settings.ollama_host == "http://localhost:11434"
    assert settings.ollama_model == "llama3.2"
    assert settings.request_timeout == 30.0
    assert settings.max_chars == 12000
    assert settings.temperature == 0.2
    assert settings.num_predict == 300
    assert settings.ollama_api_key is None
    assert settings.require_api_key is False
    assert settings.log_level == "INFO"
    assert settings.log_file == "summarizer.log"
    assert settings.verbose is False


def test_load_settings_cli_overrides_precedence(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OLLAMA_MODEL", "env-model")
    monkeypatch.setenv("NUM_PREDICT", "500")

    settings = load_settings(
        overrides={
            "ollama_model": "cli-model",
            "num_predict": 200,
        }
    )

    assert settings.ollama_model == "cli-model"
    assert settings.num_predict == 200


def test_load_settings_invalid_numeric_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REQUEST_TIMEOUT", "abc")

    with pytest.raises(ValueError, match="REQUEST_TIMEOUT"):
        load_settings()


def test_load_settings_negative_temperature(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEMPERATURE", "-0.5")

    with pytest.raises(ValueError, match="TEMPERATURE"):
        load_settings()


def test_load_settings_missing_required_credential(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OLLAMA_REQUIRE_AUTH", "true")
    monkeypatch.delenv("OLLAMA_API_KEY", raising=False)

    with pytest.raises(ValueError, match="Credencial ausente"):
        load_settings()
