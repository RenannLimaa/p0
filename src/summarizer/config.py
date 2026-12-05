from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv

VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}

PROVIDER_DEFAULTS: dict[str, dict[str, Any]] = {
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.5-flash",
        "require_api_key": True,
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "model": "llama3.2:3b",
        "require_api_key": False,
    },
}


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    llm_base_url: str
    llm_model: str
    request_timeout: float
    max_chars: int
    temperature: float
    llm_max_tokens: int
    llm_api_key: str | None = None
    require_api_key: bool = False
    log_level: str = "INFO"
    log_file: str | None = "summarizer.log"
    verbose: bool = False


def _parse_float(name: str, raw: Any) -> float:
    try:
        return float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Configuração inválida: {name} deve ser um número válido.") from exc


def _parse_int(name: str, raw: Any) -> int:
    try:
        if isinstance(raw, bool):
            raise ValueError
        return int(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Configuração inválida: {name} deve ser um número inteiro válido.") from exc


def _parse_bool(raw: str) -> bool:
    return raw.strip().lower() in {"1", "true", "yes", "sim", "on"}


def load_settings(overrides: dict[str, Any] | None = None) -> Settings:
    load_dotenv()
    opts = overrides or {}

    raw_provider = opts.get("llm_provider") if opts.get("llm_provider") is not None else os.getenv("LLM_PROVIDER")
    if raw_provider is None:
        has_legacy_ollama = bool(os.getenv("OLLAMA_HOST") or os.getenv("OLLAMA_MODEL"))
        llm_provider = "ollama" if has_legacy_ollama else "gemini"
    else:
        llm_provider = str(raw_provider).strip().lower()

    if not llm_provider:
        raise ValueError("Configuração inválida: LLM_PROVIDER está vazio.")

    provider_defaults = PROVIDER_DEFAULTS.get(llm_provider, PROVIDER_DEFAULTS["gemini"])

    raw_base_url = (
        opts.get("llm_base_url")
        if opts.get("llm_base_url") is not None
        else (os.getenv("LLM_BASE_URL") or os.getenv("OLLAMA_HOST") or provider_defaults["base_url"])
    )
    llm_base_url = str(raw_base_url).strip()

    raw_model = (
        opts.get("llm_model")
        if opts.get("llm_model") is not None
        else (os.getenv("LLM_MODEL") or os.getenv("OLLAMA_MODEL") or provider_defaults["model"])
    )
    llm_model = str(raw_model).strip()

    raw_timeout = opts["request_timeout"] if opts.get("request_timeout") is not None else os.getenv("REQUEST_TIMEOUT", "30")
    raw_max_chars = opts["max_chars"] if opts.get("max_chars") is not None else os.getenv("MAX_CHARS", "12000")
    raw_temperature = opts["temperature"] if opts.get("temperature") is not None else os.getenv("TEMPERATURE", "0.2")
    raw_max_tokens = (
        opts.get("llm_max_tokens")
        if opts.get("llm_max_tokens") is not None
        else (os.getenv("LLM_MAX_TOKENS") or os.getenv("NUM_PREDICT") or "300")
    )

    request_timeout = _parse_float("REQUEST_TIMEOUT", raw_timeout)
    max_chars = _parse_int("MAX_CHARS", raw_max_chars)
    temperature = _parse_float("TEMPERATURE", raw_temperature)
    llm_max_tokens = _parse_int("LLM_MAX_TOKENS", raw_max_tokens)

    raw_api_key = (
        opts.get("llm_api_key")
        if opts.get("llm_api_key") is not None
        else (os.getenv("LLM_API_KEY") or os.getenv("OLLAMA_API_KEY") or "")
    )
    llm_api_key = str(raw_api_key).strip() or None

    raw_require_auth = (
        opts.get("require_api_key")
        if opts.get("require_api_key") is not None
        else (
            os.getenv("LLM_REQUIRE_AUTH")
            if os.getenv("LLM_REQUIRE_AUTH") is not None
            else (
                os.getenv("OLLAMA_REQUIRE_AUTH")
                if os.getenv("OLLAMA_REQUIRE_AUTH") is not None
                else provider_defaults["require_api_key"]
            )
        )
    )
    require_api_key = raw_require_auth if isinstance(raw_require_auth, bool) else _parse_bool(str(raw_require_auth))

    raw_log_level = opts.get("log_level") if opts.get("log_level") is not None else os.getenv("LOG_LEVEL", "INFO")
    log_level = str(raw_log_level).strip().upper()

    raw_log_file = opts.get("log_file") if opts.get("log_file") is not None else os.getenv("LOG_FILE", "summarizer.log")
    log_file = str(raw_log_file).strip() or None

    raw_verbose = opts.get("verbose") if opts.get("verbose") is not None else os.getenv("VERBOSE", "false")
    verbose = raw_verbose if isinstance(raw_verbose, bool) else _parse_bool(str(raw_verbose))

    if not llm_base_url:
        raise ValueError("Configuração inválida: LLM_BASE_URL está vazio.")
    if not llm_model:
        raise ValueError("Configuração inválida: LLM_MODEL está vazio.")
    if request_timeout <= 0:
        raise ValueError("Configuração inválida: REQUEST_TIMEOUT deve ser maior que zero.")
    if max_chars <= 0:
        raise ValueError("Configuração inválida: MAX_CHARS deve ser maior que zero.")
    if temperature < 0:
        raise ValueError("Configuração inválida: TEMPERATURE não pode ser negativa.")
    if llm_max_tokens <= 0:
        raise ValueError("Configuração inválida: LLM_MAX_TOKENS deve ser maior que zero.")
    if log_level not in VALID_LOG_LEVELS:
        raise ValueError("Configuração inválida: LOG_LEVEL deve ser DEBUG, INFO, WARNING ou ERROR.")
    if require_api_key and not llm_api_key:
        raise ValueError("Credencial ausente: LLM_API_KEY é obrigatória para o provedor configurado.")

    return Settings(
        llm_provider=llm_provider,
        llm_base_url=llm_base_url,
        llm_model=llm_model,
        request_timeout=request_timeout,
        max_chars=max_chars,
        temperature=temperature,
        llm_max_tokens=llm_max_tokens,
        llm_api_key=llm_api_key,
        require_api_key=require_api_key,
        log_level=log_level,
        log_file=log_file,
        verbose=verbose,
    )
