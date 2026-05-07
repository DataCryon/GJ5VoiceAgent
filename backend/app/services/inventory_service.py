"""
GJ 5 Fashion — Inventory Service
===================================
Business logic for size/stock availability checks.
"""

from typing import Dict, Any

from app.db.supabase_client import supabase
from app.constants import Tables, Messages
from app.core.logger import logger
from app.utils.exceptions import NotFoundException, DatabaseException


async def check_size_availability(category: str, size: str) -> Dict[str, Any]:
    """
    Check whether a specific size is available for a given category.

    Args:
        category: Clothing category (e.g. 'Sherwani').
        size: Size to check (e.g. 'XL').

    Returns:
        Dict with category, size, available.

    Raises:
        NotFoundException: If no inventory record matches.
    """
    try:
        response = (
            supabase.table(Tables.INVENTORY)
            .select("category, size, available")
            .ilike("category", category)
            .ilike("size", size)
            .limit(1)
            .execute()
        )

        if not response.data:
            raise NotFoundException(
                message=f"No inventory record found for {category} in size {size}."
            )

        record = response.data[0]
        status = "in stock" if record["available"] else "out of stock"
        logger.info(f"Size check: {category} {size} → {status}")
        return record

    except NotFoundException:
        raise
    except Exception as e:
        logger.error(f"Failed to check size for {category}/{size}: {e}")
        raise DatabaseException(message="Failed to check size availability.")
