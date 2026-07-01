from __future__ import annotations

import sys

from loguru import logger


def configure_logging() -> None:
    """Configure structured, readable logs for the API process."""

    logger.remove()
    logger.add(
        sys.stderr,
        level="INFO",
        serialize=False,
        backtrace=False,
        diagnose=False,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    )
