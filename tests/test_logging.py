from __future__ import annotations

from pathlib import Path

import pytest

import summarizer.cli as cli_module
import summarizer.config as config_module
from summarizer.config import load_settings
from summarizer.logger import configure_logging


@pytest.fixture(autouse=True)
def _disable_dotenv(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config_module, "load_dotenv", lambda: None)


def test_configure_logging_writes_to_file(tmp_path: Path) -> None:
    log_path = tmp_path / "run.log"
    logger = configure_logging(log_level="INFO", log_file=str(log_path), verbose=False)
    logger.info("Etapa concluída com sucesso")

    for handler in list(logger.handlers):
        handler.flush()
        handler.close()
        logger.removeHandler(handler)

    content = log_path.read_text(encoding="utf-8")
    assert "[INFO] Etapa concluída com sucesso" in content


def test_configure_logging_verbose_writes_to_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    logger = configure_logging(log_level="INFO", log_file=None, verbose=True)
    logger.debug("Detalhe de depuração")

    for handler in list(logger.handlers):
        handler.flush()
        logger.removeHandler(handler)

    captured = capsys.readouterr()
    assert "[DEBUG] Detalhe de depuração" in captured.err


def test_load_settings_invalid_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "TRACE")

    with pytest.raises(ValueError, match="LOG_LEVEL"):
        load_settings()


def test_cli_logs_do_not_leak_secrets_or_page_content(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    log_path = tmp_path / "cli.log"
    secret = "super-secret-api-key-999"
    secret_page_text = "Conteúdo confidencial exclusivo da página web."

    monkeypatch.setattr(
        cli_module,
        "fetch_webpage",
        lambda url, timeout_seconds: f"<html><body><p>{secret_page_text}</p></body></html>",
    )
    monkeypatch.setattr(
        cli_module,
        "summarize_with_ollama",
        lambda prompt, settings: "Resumo final gerado.",
    )

    exit_code = cli_module.main(
        [
            "--url",
            "https://example.com/artigo",
            "--api-key",
            secret,
            "--log-file",
            str(log_path),
            "--log-level",
            "DEBUG",
        ]
    )

    assert exit_code == 0
    log_content = log_path.read_text(encoding="utf-8")
    assert "Iniciando sumarização" in log_content
    assert "Resumo recebido" in log_content
    assert secret not in log_content
    assert secret_page_text not in log_content


def test_cli_error_log_does_not_leak_secret(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    log_path = tmp_path / "error.log"
    secret = "super-secret-api-key-888"

    monkeypatch.setattr(
        cli_module,
        "fetch_webpage",
        lambda url, timeout_seconds: "<html><body><p>Texto</p></body></html>",
    )

    def raise_auth_error(prompt: str, settings: object) -> str:
        raise RuntimeError("Credencial inválida ou sem permissão para acessar o LLM.")

    monkeypatch.setattr(cli_module, "summarize_with_ollama", raise_auth_error)

    exit_code = cli_module.main(
        [
            "--url",
            "https://example.com/artigo",
            "--api-key",
            secret,
            "--log-file",
            str(log_path),
        ]
    )

    assert exit_code == 1
    log_content = log_path.read_text(encoding="utf-8")
    assert "Execução encerrada com erro" in log_content
    assert secret not in log_content
