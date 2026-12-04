from __future__ import annotations

import json

import httpx
import pytest

from summarizer.config import Settings
from summarizer.llm_client import summarize_with_llm


def _make_settings(**kwargs: object) -> Settings:
    defaults: dict[str, object] = {
        "llm_provider": "gemini",
        "llm_base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "llm_model": "gemini-2.5-flash",
        "request_timeout": 10.0,
        "max_chars": 12000,
        "temperature": 0.2,
        "llm_max_tokens": 300,
        "llm_api_key": "test-key",
        "require_api_key": True,
    }
    defaults.update(kwargs)
    return Settings(**defaults)  # type: ignore[arg-type]


def test_summarize_success_payload_and_auth_header() -> None:
    captured_headers: dict[str, str] = {}
    captured_payload: dict[str, object] = {}
    captured_url = ""

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal captured_url
        captured_url = str(request.url)
        captured_headers.update(dict(request.headers))
        captured_payload.update(json.loads(request.content))
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Resumo curto e claro."}}]},
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings(llm_api_key="super-secret-token", temperature=0.4, llm_max_tokens=512)

    result = summarize_with_llm("Resuma", settings, client=client)

    assert result == "Resumo curto e claro."
    assert captured_url.endswith("/chat/completions")
    assert captured_headers.get("authorization") == "Bearer super-secret-token"
    assert captured_payload["model"] == "gemini-2.5-flash"
    assert captured_payload["messages"] == [{"role": "user", "content": "Resuma"}]
    assert captured_payload["temperature"] == 0.4
    assert captured_payload["max_tokens"] == 512


@pytest.mark.parametrize("status_code", [401, 403])
def test_summarize_invalid_credential_does_not_leak_secret(status_code: int) -> None:
    secret = "secret-token-xyz-123"

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, json={"error": "unauthorized"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings(llm_api_key=secret)

    with pytest.raises(RuntimeError, match="Credencial inválida") as exc_info:
        summarize_with_llm("Resuma", settings, client=client)

    assert secret not in str(exc_info.value)


def test_summarize_model_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "model not found"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings()

    with pytest.raises(RuntimeError, match="Modelo ou endpoint não encontrado"):
        summarize_with_llm("Resuma", settings, client=client)


def test_summarize_rate_limit_429() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": "rate limit exceeded"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings()

    with pytest.raises(RuntimeError, match="429"):
        summarize_with_llm("Resuma", settings, client=client)


def test_summarize_timeout() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings()

    with pytest.raises(RuntimeError, match="Timeout"):
        summarize_with_llm("Resuma", settings, client=client)


def test_summarize_connection_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings()

    with pytest.raises(RuntimeError, match="Não foi possível conectar ao provedor LLM"):
        summarize_with_llm("Resuma", settings, client=client)


def test_summarize_invalid_json_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="<html>not json</html>")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings()

    with pytest.raises(RuntimeError, match="formato inesperado"):
        summarize_with_llm("Resuma", settings, client=client)


def test_summarize_empty_choices_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": []})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings()

    with pytest.raises(RuntimeError, match="resposta vazia"):
        summarize_with_llm("Resuma", settings, client=client)


def test_summarize_empty_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": "   "}}]})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    settings = _make_settings()

    with pytest.raises(RuntimeError, match="resposta vazia"):
        summarize_with_llm("Resuma", settings, client=client)
