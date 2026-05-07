"""
GJ 5 Fashion — Response Formatter
===================================
Utility to build consistent API responses across all endpoints.
"""

from typing import Any, Optional
from app.schemas.response import APIResponse


def success_response(
    message: str,
    data: Optional[Any] = None,
) -> dict:
    """Build a standardized success response."""
    return APIResponse(
        success=True,
        message=message,
        data=data,
    ).model_dump()


def error_response(
    message: str,
    data: Optional[Any] = None,
) -> dict:
    """Build a standardized error response."""
    return APIResponse(
        success=False,
        message=message,
        data=data,
    ).model_dump()
