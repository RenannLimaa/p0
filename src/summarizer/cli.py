from __future__ import annotations

import sys

from summarizer.config import load_settings
from summarizer.extractor import extract_text_from_html
from summarizer.fetcher import fetch_webpage
from summarizer.input_reader import read_url
from summarizer.llm_client import summarize_with_ollama
from summarizer.presenter import print_summary
from summarizer.prompt import build_summary_prompt


def main() -> int:
    try:
        settings = load_settings()
        url = read_url()
        html = fetch_webpage(url, timeout_seconds=settings.request_timeout)
        text = extract_text_from_html(html, max_chars=settings.max_chars)
        prompt = build_summary_prompt(text)
        summary = summarize_with_ollama(prompt, settings)
        print_summary(url, summary)
        return 0
    except Exception as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
