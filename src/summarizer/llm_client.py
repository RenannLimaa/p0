from __future__ import annotations

import httpx

from summarizer.config import Settings


def summarize_with_llm(
    prompt: str,
    settings: Settings,
    client: httpx.Client | None = None,
) -> str:
    endpoint = f"{settings.llm_base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": settings.llm_model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": settings.temperature,
        "max_tokens": settings.llm_max_tokens,
    }
    headers: dict[str, str] = {}
    if settings.llm_api_key:
        headers["Authorization"] = f"Bearer {settings.llm_api_key}"

    try:
        if client is not None:
            response = client.post(endpoint, json=payload, headers=headers, timeout=settings.request_timeout)
        else:
            response = httpx.post(endpoint, json=payload, headers=headers, timeout=settings.request_timeout)
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise RuntimeError("Timeout na comunicação com o LLM.") from exc
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in {401, 403}:
            raise RuntimeError("Credencial inválida ou sem permissão para acessar o LLM.") from exc
        if exc.response.status_code == 404:
            raise RuntimeError(
                "Modelo ou endpoint não encontrado no provedor LLM. Verifique LLM_MODEL e LLM_BASE_URL."
            ) from exc
        if exc.response.status_code == 429:
            raise RuntimeError("Limite de requisições ou cota excedida no provedor LLM (HTTP 429).") from exc
        raise RuntimeError(f"Erro HTTP no LLM (status {exc.response.status_code}).") from exc
    except httpx.HTTPError as exc:
        raise RuntimeError(
            "Não foi possível conectar ao provedor LLM. Confirme LLM_BASE_URL e sua conexão."
        ) from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError("O LLM retornou uma resposta em formato inesperado (JSON inválido).") from exc

    if not isinstance(data, dict):
        raise RuntimeError("O LLM retornou uma resposta em formato inesperado.")

    choices = data.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise RuntimeError("O LLM retornou uma resposta vazia ou inesperada.")

    message = choices[0].get("message")
    if not isinstance(message, dict):
        raise RuntimeError("O LLM retornou uma resposta vazia ou inesperada.")

    content = message.get("content")
    result = content.strip() if isinstance(content, str) else ""
    if not result:
        raise RuntimeError("O LLM retornou uma resposta vazia ou inesperada.")

    return result
