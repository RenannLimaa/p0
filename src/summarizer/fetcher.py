from __future__ import annotations

import httpx


USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


def fetch_webpage(url: str, timeout_seconds: float) -> str:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml",
    }

    try:
        response = httpx.get(url, headers=headers, timeout=timeout_seconds, follow_redirects=True)
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise RuntimeError("Timeout ao acessar a página informada.") from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(f"Falha ao acessar a página (HTTP {exc.response.status_code}).") from exc
    except httpx.HTTPError as exc:
        raise RuntimeError("Falha de comunicação ao acessar a página.") from exc

    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type:
        raise RuntimeError("A URL não retornou um conteúdo HTML válido.")

    return response.text
