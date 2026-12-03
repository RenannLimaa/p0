from __future__ import annotations

import pytest

from summarizer.cli import parse_args
from summarizer.input_reader import read_url
from summarizer.prompt import build_summary_prompt


def test_read_url_valid_cli_argument() -> None:
    url = read_url("  https://example.com/article  ")
    assert url == "https://example.com/article"


def test_read_url_empty_raises() -> None:
    with pytest.raises(ValueError, match="Entrada vazia"):
        read_url("   ")


def test_read_url_invalid_scheme_raises() -> None:
    with pytest.raises(ValueError, match="URL inválida"):
        read_url("ftp://example.com/file")


def test_build_summary_prompt_includes_format_and_content() -> None:
    prompt = build_summary_prompt("Texto de exemplo")

    assert "Dados importantes" in prompt
    assert "Texto de exemplo" in prompt


def test_parse_args_cli_flags() -> None:
    args = parse_args(
        [
            "--url",
            "https://example.com",
            "--model",
            "llama3.2:3b",
            "--num-predict",
            "250",
            "--temperature",
            "0.1",
        ]
    )

    assert args.flag_url == "https://example.com"
    assert args.ollama_model == "llama3.2:3b"
    assert args.num_predict == 250
    assert args.temperature == 0.1
