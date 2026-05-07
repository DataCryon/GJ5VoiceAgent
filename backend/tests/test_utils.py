"""
GJ 5 Fashion — Utility Tests
===============================
Unit tests for phone validation, date utilities, and response formatting.
"""

import pytest
from datetime import date, timedelta

from app.utils.phone_validator import validate_phone, format_phone
from app.utils.date_utils import parse_date, is_future_date, format_date
from app.utils.response_formatter import success_response, error_response


# ====================================================================
# PHONE VALIDATION
# ====================================================================

class TestPhoneValidator:
    """Tests for phone number validation and formatting."""

    def test_valid_indian_number_with_code(self):
        assert validate_phone("+919876543210") is True

    def test_valid_indian_number_without_code(self):
        assert validate_phone("9876543210") is True

    def test_invalid_phone_number(self):
        assert validate_phone("12345") is False

    def test_format_phone_e164(self):
        result = format_phone("9876543210")
        assert result == "+919876543210"

    def test_format_phone_invalid(self):
        result = format_phone("12345")
        assert result is None


# ====================================================================
# DATE UTILITIES
# ====================================================================

class TestDateUtils:
    """Tests for date parsing and validation."""

    def test_parse_iso_date(self):
        result = parse_date("2026-02-14")
        assert result == date(2026, 2, 14)

    def test_parse_readable_date(self):
        result = parse_date("Feb 14, 2026")
        assert result == date(2026, 2, 14)

    def test_parse_invalid_date(self):
        result = parse_date("not-a-date")
        assert result is None

    def test_is_future_date_true(self):
        future = (date.today() + timedelta(days=30)).isoformat()
        assert is_future_date(future) is True

    def test_is_future_date_false(self):
        past = (date.today() - timedelta(days=1)).isoformat()
        assert is_future_date(past) is False

    def test_format_date(self):
        d = date(2026, 2, 14)
        assert format_date(d) == "14 February 2026"


# ====================================================================
# RESPONSE FORMATTER
# ====================================================================

class TestResponseFormatter:
    """Tests for the response formatter utility."""

    def test_success_response_structure(self):
        result = success_response(message="OK", data={"key": "value"})
        assert result["success"] is True
        assert result["message"] == "OK"
        assert result["data"] == {"key": "value"}

    def test_error_response_structure(self):
        result = error_response(message="Failed")
        assert result["success"] is False
        assert result["message"] == "Failed"
        assert result["data"] is None
