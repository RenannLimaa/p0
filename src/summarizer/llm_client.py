from __future__ import annotations

import httpx

from summarizer.config import Settings


def summarize_with_ollama(
    prompt: str,
    settings: Settings,
    client: httpx.Client | None = None,
) -> str:
    endpoint = f"{settings.ollama_host.rstrip('/')}/api/generate"
    payload = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": settings.temperature,
            "num_predict": settings.num_predict,
        },
    }
    headers: dict[str, str] = {}
    if settings.ollama_api_key:
        headers["Authorization"] = f"Bearer {settings.ollama_api_key}"

    try:
        if client is not None:
            response = client.post(endpoint, json=payload, headers=headers, timeout=settings.request_timeout)
        else:
            response = httpx.post(endpoint, json=payload, headers=headers, timeout=settings.request_timeout)
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise RuntimeError("Timeout na comunicação com o LLM (Ollama).") from exc
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in {401, 403}:
            raise RuntimeError("Credencial inválida ou sem permissão para acessar o LLM.") from exc
        if exc.response.status_code == 404:
            raise RuntimeError(
                "Modelo não encontrado no Ollama. Verifique OLLAMA_MODEL e se o modelo está instalado."
            ) from exc
        raise RuntimeError(f"Erro HTTP no LLM (status {exc.response.status_code}).") from exc
    except httpx.HTTPError as exc:
        raise RuntimeError(
            "Não foi possível conectar ao Ollama. Confirme se o serviço está ativo em OLLAMA_HOST."
        ) from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError("O LLM retornou uma resposta em formato inesperado (JSON inválido).") from exc

    if not isinstance(data, dict):
        raise RuntimeError("O LLM retornou uma resposta em formato inesperado.")

    result = str(data.get("response", "")).strip()
    if not result:
        raise RuntimeError("O LLM retornou uma resposta vazia ou inesperada.")

    return result
