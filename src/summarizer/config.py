from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    ollama_host: str
    ollama_model: str
    request_timeout: float
    max_chars: int
    temperature: float
    num_predict: int


def load_settings() -> Settings:
    load_dotenv()

    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434").strip()
    ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2").strip()

    request_timeout = float(os.getenv("REQUEST_TIMEOUT", "30"))
    max_chars = int(os.getenv("MAX_CHARS", "12000"))
    temperature = float(os.getenv("TEMPERATURE", "0.2"))
    num_predict = int(os.getenv("NUM_PREDICT", "300"))

    if not ollama_host:
        raise ValueError("Configuração inválida: OLLAMA_HOST está vazio.")
    if not ollama_model:
        raise ValueError("Configuração inválida: OLLAMA_MODEL está vazio.")
    if request_timeout <= 0:
        raise ValueError("Configuração inválida: REQUEST_TIMEOUT deve ser maior que zero.")
    if max_chars <= 0:
        raise ValueError("Configuração inválida: MAX_CHARS deve ser maior que zero.")
    if num_predict <= 0:
        raise ValueError("Configuração inválida: NUM_PREDICT deve ser maior que zero.")

    return Settings(
        ollama_host=ollama_host,
        ollama_model=ollama_model,
        request_timeout=request_timeout,
        max_chars=max_chars,
        temperature=temperature,
        num_predict=num_predict,
    )
