"""
GJ 5 Fashion — Inventory Routes
==================================
REST endpoints for inventory / size availability checks.
"""

from fastapi import APIRouter, Depends, Query

from app.services import inventory_service
from app.schemas.response import APIResponse
from app.utils.response_formatter import success_response
from app.constants import Messages
from app.dependencies.validators import validate_category

router = APIRouter()


@router.get(
    "/check-size",
    response_model=APIResponse,
    summary="Check size availability",
    description="Checks whether a specific size is available for a given clothing category.",
)
async def check_size(
    category: str = Depends(validate_category),
    size: str = Query(..., description="Size to check (e.g. 'XL', 'M', 'Free Size')"),
):
    """Check size availability for a category."""
    result = await inventory_service.check_size_availability(category, size)
    return success_response(
        message=Messages.SIZE_CHECKED,
        data=result,
    )
