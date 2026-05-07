"""
GJ 5 Fashion — Centralized Logger
===================================
Uses loguru for structured, colored, file-rotated logging.
Import `logger` from this module anywhere in the app.
"""

import sys
from loguru import logger as _logger

from app.core.config import settings


def _setup_logger():
    """Configure loguru with console + file sinks."""

    # Remove default handler
    _logger.remove()

    # Console sink — pretty colored output
    _logger.add(
        sys.stdout,
        level=settings.LOG_LEVEL,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — "
            "<level>{message}</level>"
        ),
        colorize=True,
    )

    # File sink — rotated daily, kept for 7 days
    _logger.add(
        "logs/gj5_{time:YYYY-MM-DD}.log",
        level="DEBUG",
        rotation="00:00",      # New file at midnight
        retention="7 days",    # Auto-cleanup
        compression="zip",     # Compress old logs
        format=(
            "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
            "{name}:{function}:{line} — {message}"
        ),
    )

    return _logger


# Singleton logger instance
logger = _setup_logger()
