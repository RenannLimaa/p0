from __future__ import annotations

import pytest

import summarizer.config as config_module
from summarizer.config import load_settings


@pytest.fixture(autouse=True)
def _disable_dotenv(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config_module, "load_dotenv", lambda: None)


def test_load_settings_gemini_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "LLM_PROVIDER",
        "LLM_BASE_URL",
        "LLM_MODEL",
        "LLM_MAX_TOKENS",
        "LLM_API_KEY",
        "LLM_REQUIRE_AUTH",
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

    settings = load_settings(overrides={"llm_api_key": "gemini-test-key"})

    assert settings.llm_provider == "gemini"
    assert settings.llm_base_url == "https://generativelanguage.googleapis.com/v1beta/openai"
    assert settings.llm_model == "gemini-2.5-flash"
    assert settings.request_timeout == 30.0
    assert settings.max_chars == 12000
    assert settings.temperature == 0.2
    assert settings.llm_max_tokens == 300
    assert settings.llm_api_key == "gemini-test-key"
    assert settings.require_api_key is True
    assert settings.log_level == "INFO"
    assert settings.log_file == "summarizer.log"
    assert settings.verbose is False


def test_load_settings_ollama_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "LLM_BASE_URL",
        "LLM_MODEL",
        "LLM_API_KEY",
        "LLM_REQUIRE_AUTH",
        "OLLAMA_HOST",
        "OLLAMA_MODEL",
        "OLLAMA_API_KEY",
        "OLLAMA_REQUIRE_AUTH",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "ollama")

    settings = load_settings()

    assert settings.llm_provider == "ollama"
    assert settings.llm_base_url == "http://localhost:11434/v1"
    assert settings.llm_model == "llama3.2:3b"
    assert settings.llm_api_key is None
    assert settings.require_api_key is False
    assert settings.log_level == "INFO"
    assert settings.log_file == "summarizer.log"
    assert settings.verbose is False


def test_load_settings_cli_overrides_precedence(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL", "env-model")
    monkeypatch.setenv("LLM_MAX_TOKENS", "500")

    settings = load_settings(
        overrides={
            "llm_model": "cli-model",
            "llm_max_tokens": 200,
        }
    )

    assert settings.llm_model == "cli-model"
    assert settings.llm_max_tokens == 200


def test_load_settings_invalid_numeric_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("REQUEST_TIMEOUT", "abc")

    with pytest.raises(ValueError, match="REQUEST_TIMEOUT"):
        load_settings()


def test_load_settings_negative_temperature(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("TEMPERATURE", "-0.5")

    with pytest.raises(ValueError, match="TEMPERATURE"):
        load_settings()


def test_load_settings_missing_required_credential(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("OLLAMA_API_KEY", raising=False)

    with pytest.raises(ValueError, match="Credencial ausente"):
        load_settings()
