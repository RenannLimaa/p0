from __future__ import annotations

import argparse
import sys

from summarizer.config import load_settings
from summarizer.extractor import extract_text_from_html
from summarizer.fetcher import fetch_webpage
from summarizer.input_reader import read_url
from summarizer.llm_client import summarize_with_ollama
from summarizer.presenter import print_summary
from summarizer.prompt import build_summary_prompt


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="webpage-summarizer",
        description="Resume o conteúdo de uma página web usando um LLM via Ollama.",
    )
    parser.add_argument("positional_url", nargs="?", default=None, help="URL da página para resumir.")
    parser.add_argument("--url", dest="flag_url", default=None, help="URL da página para resumir.")
    parser.add_argument("--host", dest="ollama_host", default=None, help="URL do servidor Ollama.")
    parser.add_argument("--model", dest="ollama_model", default=None, help="Nome do modelo no Ollama.")
    parser.add_argument("--timeout", dest="request_timeout", type=float, default=None, help="Timeout em segundos.")
    parser.add_argument("--max-chars", dest="max_chars", type=int, default=None, help="Máximo de caracteres extraídos da página.")
    parser.add_argument("--temperature", dest="temperature", type=float, default=None, help="Temperatura de geração.")
    parser.add_argument("--num-predict", dest="num_predict", type=int, default=None, help="Limite de tokens gerados pelo Ollama.")
    parser.add_argument("--api-key", dest="ollama_api_key", default=None, help="Chave de API opcional para o endpoint Ollama.")
    parser.add_argument(
        "--require-auth",
        dest="require_api_key",
        action="store_true",
        default=None,
        help="Exige OLLAMA_API_KEY configurada antes de enviar a requisição.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    overrides = {
        "ollama_host": args.ollama_host,
        "ollama_model": args.ollama_model,
        "request_timeout": args.request_timeout,
        "max_chars": args.max_chars,
        "temperature": args.temperature,
        "num_predict": args.num_predict,
        "ollama_api_key": args.ollama_api_key,
        "require_api_key": args.require_api_key,
    }
    provided_url = args.flag_url if args.flag_url is not None else args.positional_url

    try:
        settings = load_settings(overrides=overrides)
        url = read_url(provided_url)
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
