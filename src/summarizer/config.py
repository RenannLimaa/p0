from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv

VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}


@dataclass(frozen=True)
class Settings:
    ollama_host: str
    ollama_model: str
    request_timeout: float
    max_chars: int
    temperature: float
    num_predict: int
    ollama_api_key: str | None = None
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

    ollama_host = str(
        opts["ollama_host"] if opts.get("ollama_host") is not None else os.getenv("OLLAMA_HOST", "http://localhost:11434")
    ).strip()
    ollama_model = str(
        opts["ollama_model"] if opts.get("ollama_model") is not None else os.getenv("OLLAMA_MODEL", "llama3.2")
    ).strip()

    raw_timeout = opts["request_timeout"] if opts.get("request_timeout") is not None else os.getenv("REQUEST_TIMEOUT", "30")
    raw_max_chars = opts["max_chars"] if opts.get("max_chars") is not None else os.getenv("MAX_CHARS", "12000")
    raw_temperature = opts["temperature"] if opts.get("temperature") is not None else os.getenv("TEMPERATURE", "0.2")
    raw_num_predict = opts["num_predict"] if opts.get("num_predict") is not None else os.getenv("NUM_PREDICT", "300")

    request_timeout = _parse_float("REQUEST_TIMEOUT", raw_timeout)
    max_chars = _parse_int("MAX_CHARS", raw_max_chars)
    temperature = _parse_float("TEMPERATURE", raw_temperature)
    num_predict = _parse_int("NUM_PREDICT", raw_num_predict)

    raw_api_key = opts["ollama_api_key"] if opts.get("ollama_api_key") is not None else os.getenv("OLLAMA_API_KEY", "")
    ollama_api_key = str(raw_api_key).strip() or None

    raw_require_auth = (
        opts["require_api_key"]
        if opts.get("require_api_key") is not None
        else os.getenv("OLLAMA_REQUIRE_AUTH", "false")
    )
    require_api_key = raw_require_auth if isinstance(raw_require_auth, bool) else _parse_bool(str(raw_require_auth))

    raw_log_level = opts["log_level"] if opts.get("log_level") is not None else os.getenv("LOG_LEVEL", "INFO")
    log_level = str(raw_log_level).strip().upper()

    raw_log_file = opts["log_file"] if opts.get("log_file") is not None else os.getenv("LOG_FILE", "summarizer.log")
    log_file = str(raw_log_file).strip() or None

    raw_verbose = opts["verbose"] if opts.get("verbose") is not None else os.getenv("VERBOSE", "false")
    verbose = raw_verbose if isinstance(raw_verbose, bool) else _parse_bool(str(raw_verbose))

    if not ollama_host:
        raise ValueError("Configuração inválida: OLLAMA_HOST está vazio.")
    if not ollama_model:
        raise ValueError("Configuração inválida: OLLAMA_MODEL está vazio.")
    if request_timeout <= 0:
        raise ValueError("Configuração inválida: REQUEST_TIMEOUT deve ser maior que zero.")
    if max_chars <= 0:
        raise ValueError("Configuração inválida: MAX_CHARS deve ser maior que zero.")
    if temperature < 0:
        raise ValueError("Configuração inválida: TEMPERATURE não pode ser negativa.")
    if num_predict <= 0:
        raise ValueError("Configuração inválida: NUM_PREDICT deve ser maior que zero.")
    if log_level not in VALID_LOG_LEVELS:
        raise ValueError("Configuração inválida: LOG_LEVEL deve ser DEBUG, INFO, WARNING ou ERROR.")
    if require_api_key and not ollama_api_key:
        raise ValueError("Credencial ausente: OLLAMA_API_KEY é obrigatória quando OLLAMA_REQUIRE_AUTH=true.")

    return Settings(
        ollama_host=ollama_host,
        ollama_model=ollama_model,
        request_timeout=request_timeout,
        max_chars=max_chars,
        temperature=temperature,
        num_predict=num_predict,
        ollama_api_key=ollama_api_key,
        require_api_key=require_api_key,
        log_level=log_level,
        log_file=log_file,
        verbose=verbose,
    )
