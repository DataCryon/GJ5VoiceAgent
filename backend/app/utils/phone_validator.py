"""
GJ 5 Fashion — Phone Validation
=================================
Validates and normalizes phone numbers using the phonenumbers library.
"""

import phonenumbers
from typing import Optional

from app.core.logger import logger


def validate_phone(phone: str, default_region: str = "IN") -> bool:
    """
    Validate whether a phone number string is a valid number.

    Args:
        phone: Raw phone string (e.g. '+919876543210', '9876543210').
        default_region: ISO country code for numbers without a country prefix.

    Returns:
        True if the number is valid.
    """
    try:
        parsed = phonenumbers.parse(phone, default_region)
        return phonenumbers.is_valid_number(parsed)
    except phonenumbers.NumberParseException as e:
        logger.warning(f"Phone validation failed for '{phone}': {e}")
        return False


def format_phone(phone: str, default_region: str = "IN") -> Optional[str]:
    """
    Normalize a phone number to E.164 format (e.g. '+919876543210').
    Returns None if the number is invalid.
    """
    try:
        parsed = phonenumbers.parse(phone, default_region)
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(
                parsed, phonenumbers.PhoneNumberFormat.E164
            )
        return None
    except phonenumbers.NumberParseException:
        return None
