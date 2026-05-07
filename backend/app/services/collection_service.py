"""
GJ 5 Fashion — Collection Service
====================================
Business logic for collection/category pricing operations.
"""

from typing import Dict, Any

from app.db.supabase_client import supabase
from app.constants import Tables, Messages
from app.core.logger import logger
from app.utils.exceptions import NotFoundException, DatabaseException


async def get_collection_price(category: str) -> Dict[str, Any]:
    """
    Fetch the starting price for a specific clothing category.

    Args:
        category: Category name (already validated by dependency).

    Returns:
        Dict with category, starting_price, available.

    Raises:
        NotFoundException: If the category does not exist.
    """
    try:
        response = (
            supabase.table(Tables.COLLECTIONS)
            .select("category, starting_price, available")
            .ilike("category", category)
            .limit(1)
            .execute()
        )

        if not response.data:
            raise NotFoundException(message=Messages.CATEGORY_NOT_FOUND)

        collection = response.data[0]
        logger.info(
            f"Collection price for '{category}': ₹{collection['starting_price']}"
        )
        return collection

    except NotFoundException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch collection price for '{category}': {e}")
        raise DatabaseException(message="Failed to retrieve collection price.")
