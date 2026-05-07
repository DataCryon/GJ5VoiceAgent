"""
GJ 5 Fashion — Date Utilities
===============================
Helper functions for date parsing, formatting, and validation.
"""

from datetime import datetime, date
from typing import Optional
from dateutil import parser as date_parser

from app.core.logger import logger


def parse_date(date_string: str) -> Optional[date]:
    """
    Parse a human-readable date string into a Python date object.
    Supports multiple formats: YYYY-MM-DD, DD/MM/YYYY, "Feb 14, 2026", etc.

    Returns None if parsing fails.
    """
    try:
        parsed = date_parser.parse(date_string)
        return parsed.date()
    except (ValueError, TypeError) as e:
        logger.warning(f"Failed to parse date '{date_string}': {e}")
        return None


def is_future_date(date_string: str) -> bool:
    """Check whether the given date string is in the future."""
    parsed = parse_date(date_string)
    if parsed is None:
        return False
    return parsed > date.today()


def format_date(date_obj: date, fmt: str = "%d %B %Y") -> str:
    """
    Format a date object into a readable string.
    Default: '14 February 2026'
    """
    return date_obj.strftime(fmt)


def today_formatted(fmt: str = "%Y-%m-%d") -> str:
    """Return today's date as a formatted string."""
    return date.today().strftime(fmt)
