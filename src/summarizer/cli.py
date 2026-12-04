from __future__ import annotations

import argparse
import logging
import sys
import time

from summarizer.config import load_settings
from summarizer.extractor import extract_text_from_html
from summarizer.fetcher import fetch_webpage
from summarizer.input_reader import read_url
from summarizer.llm_client import summarize_with_llm
from summarizer.logger import configure_logging
from summarizer.presenter import print_summary
from summarizer.prompt import build_summary_prompt


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="webpage-summarizer",
        description="Resume o conteúdo de uma página web em português usando um LLM (Gemini ou Ollama).",
    )
    parser.add_argument("positional_url", nargs="?", default=None, help="URL da página para resumir.")
    parser.add_argument("--url", dest="flag_url", default=None, help="URL da página para resumir.")
    parser.add_argument("--provider", dest="llm_provider", default=None, help="Provedor LLM (ex.: gemini, ollama).")
    parser.add_argument("--base-url", "--host", dest="llm_base_url", default=None, help="URL base OpenAI-compatível do provedor LLM.")
    parser.add_argument("--model", dest="llm_model", default=None, help="Nome do modelo no provedor LLM.")
    parser.add_argument("--timeout", dest="request_timeout", type=float, default=None, help="Timeout em segundos.")
    parser.add_argument("--max-chars", dest="max_chars", type=int, default=None, help="Máximo de caracteres extraídos da página.")
    parser.add_argument("--temperature", dest="temperature", type=float, default=None, help="Temperatura de geração.")
    parser.add_argument("--max-tokens", "--num-predict", dest="llm_max_tokens", type=int, default=None, help="Limite máximo de tokens na resposta.")
    parser.add_argument("--api-key", dest="llm_api_key", default=None, help="Chave de API para o provedor LLM.")
    parser.add_argument(
        "--require-auth",
        dest="require_api_key",
        action="store_true",
        default=None,
        help="Exige LLM_API_KEY configurada antes de enviar a requisição.",
    )
    parser.add_argument("--log-level", dest="log_level", default=None, help="Nível de log (DEBUG, INFO, WARNING, ERROR).")
    parser.add_argument("--log-file", dest="log_file", default=None, help="Caminho do arquivo de log (vazio desabilita).")
    parser.add_argument(
        "--verbose",
        dest="verbose",
        action="store_true",
        default=None,
        help="Exibe logs detalhados de execução no stderr.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    overrides = {
        "llm_provider": args.llm_provider,
        "llm_base_url": args.llm_base_url,
        "llm_model": args.llm_model,
        "request_timeout": args.request_timeout,
        "max_chars": args.max_chars,
        "temperature": args.temperature,
        "llm_max_tokens": args.llm_max_tokens,
        "llm_api_key": args.llm_api_key,
        "require_api_key": args.require_api_key,
        "log_level": args.log_level,
        "log_file": args.log_file,
        "verbose": args.verbose,
    }
    provided_url = args.flag_url if args.flag_url is not None else args.positional_url
    logger: logging.Logger | None = None

    try:
        settings = load_settings(overrides=overrides)
        logger = configure_logging(
            log_level=settings.log_level,
            log_file=settings.log_file,
            verbose=settings.verbose,
        )
        logger.info(
            "Iniciando sumarização | provider=%s model=%s base_url=%s timeout=%.1fs temperature=%.2f max_tokens=%d auth=%s",
            settings.llm_provider,
            settings.llm_model,
            settings.llm_base_url,
            settings.request_timeout,
            settings.temperature,
            settings.llm_max_tokens,
            "configured" if settings.llm_api_key else "none",
        )

        url = read_url(provided_url)
        logger.info("URL validada | url=%s", url)

        html = fetch_webpage(url, timeout_seconds=settings.request_timeout)
        logger.info("Página baixada | html_chars=%d", len(html))

        text = extract_text_from_html(html, max_chars=settings.max_chars)
        logger.info("Texto extraído | extracted_chars=%d max_chars=%d", len(text), settings.max_chars)

        prompt = build_summary_prompt(text)
        logger.debug("Prompt preparado | prompt_chars=%d", len(prompt))

        started_at = time.monotonic()
        summary = summarize_with_llm(prompt, settings)
        elapsed_ms = int((time.monotonic() - started_at) * 1000)
        logger.info("Resumo recebido | response_chars=%d duration_ms=%d", len(summary), elapsed_ms)

        print_summary(url, summary)
        return 0
    except Exception as exc:
        if logger is not None:
            logger.error("Execução encerrada com erro: %s", exc)
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
