from __future__ import annotations

from urllib.parse import urlparse


def read_url(provided_url: str | None = None) -> str:
    if provided_url is not None:
        user_input = provided_url.strip()
    else:
        user_input = input("Digite a URL da página para resumir: ").strip()

    if not user_input:
        raise ValueError("Entrada vazia. Informe uma URL válida.")

    parsed = urlparse(user_input)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL inválida. Use uma URL completa começando com http:// ou https://")

    return user_input
