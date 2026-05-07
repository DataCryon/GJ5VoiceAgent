"""
GJ 5 Fashion — Collection Routes
===================================
REST endpoints for collection/category pricing queries.
"""

from fastapi import APIRouter, Depends

from app.services import collection_service
from app.schemas.response import APIResponse
from app.utils.response_formatter import success_response
from app.constants import Messages
from app.dependencies.validators import validate_category

router = APIRouter()


@router.get(
    "/collection-price",
    response_model=APIResponse,
    summary="Get collection price by category",
    description="Returns the starting price and availability for a specific clothing category.",
)
async def get_collection_price(category: str = Depends(validate_category)):
    """Fetch price details for a clothing category."""
    collection = await collection_service.get_collection_price(category)
    return success_response(
        message=Messages.COLLECTION_PRICE_FETCHED,
        data=collection,
    )
