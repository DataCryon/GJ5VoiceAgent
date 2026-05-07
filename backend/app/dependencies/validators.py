"""
GJ 5 Fashion — Request Validators
===================================
Reusable query-parameter validators used as FastAPI dependencies.
"""

from fastapi import Query

from app.constants import SUPPORTED_CITIES, SUPPORTED_CATEGORIES, SUPPORTED_SIZES, Messages
from app.utils.exceptions import BadRequestException


def validate_city(city: str = Query(..., description="Branch city name")) -> str:
    """Validate that the city is in the supported list (case-insensitive)."""
    normalized = city.strip().title()
    if normalized not in SUPPORTED_CITIES:
        raise BadRequestException(
            message=Messages.INVALID_CITY.format(cities=", ".join(SUPPORTED_CITIES))
        )
    return normalized


def validate_category(
    category: str = Query(..., description="Collection category name"),
) -> str:
    """Validate that the category is in the supported list (case-insensitive)."""
    normalized = category.strip().title()
    if normalized not in SUPPORTED_CATEGORIES:
        raise BadRequestException(
            message=Messages.INVALID_CATEGORY.format(
                categories=", ".join(SUPPORTED_CATEGORIES)
            )
        )
    return normalized
