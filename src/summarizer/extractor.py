from __future__ import annotations

from bs4 import BeautifulSoup


def extract_text_from_html(html: str, max_chars: int) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "noscript", "svg"]):
        tag.decompose()

    text = " ".join(soup.stripped_strings)
    text = " ".join(text.split())

    if not text:
        raise RuntimeError("Não foi possível extrair texto útil da página.")

    return text[:max_chars]
