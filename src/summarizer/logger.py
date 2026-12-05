from __future__ import annotations

import logging
import sys
from pathlib import Path

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(message)s"


def configure_logging(
    log_level: str = "INFO",
    log_file: str | None = "summarizer.log",
    verbose: bool = False,
) -> logging.Logger:
    logger = logging.getLogger("summarizer")

    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)

    effective_level = logging.DEBUG if verbose else getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(effective_level)
    logger.propagate = False

    formatter = logging.Formatter(LOG_FORMAT)

    if log_file:
        path = Path(log_file)
        if path.parent and str(path.parent) != ".":
            path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(path, encoding="utf-8")
        file_handler.setLevel(effective_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    if verbose or log_level.upper() == "DEBUG":
        stream_handler = logging.StreamHandler(sys.stderr)
        stream_handler.setLevel(effective_level)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    # Prevent third-party HTTP libraries from logging request headers or tokens.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    return logger
