"""
GJ 5 Fashion — Custom Exceptions
==================================
Domain-specific exceptions for clean error propagation.
These are caught by the global error handler middleware.
"""

from typing import Optional, Any


class GJ5Exception(Exception):
    """Base exception for all GJ 5 Fashion errors."""

    def __init__(
        self,
        message: str = "An unexpected error occurred.",
        status_code: int = 500,
        data: Optional[Any] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.data = data
        super().__init__(self.message)


class NotFoundException(GJ5Exception):
    """Resource not found (HTTP 404)."""

    def __init__(self, message: str = "Resource not found.", data: Optional[Any] = None):
        super().__init__(message=message, status_code=404, data=data)


class BadRequestException(GJ5Exception):
    """Invalid request (HTTP 400)."""

    def __init__(self, message: str = "Bad request.", data: Optional[Any] = None):
        super().__init__(message=message, status_code=400, data=data)


class ValidationException(GJ5Exception):
    """Validation failure (HTTP 422)."""

    def __init__(self, message: str = "Validation error.", data: Optional[Any] = None):
        super().__init__(message=message, status_code=422, data=data)


class DatabaseException(GJ5Exception):
    """Database operation failure (HTTP 500)."""

    def __init__(self, message: str = "Database error.", data: Optional[Any] = None):
        super().__init__(message=message, status_code=500, data=data)
