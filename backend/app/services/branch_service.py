"""
GJ 5 Fashion — Branch Service
===============================
Business logic for branch-related operations.
"""

from typing import List, Optional, Dict, Any

from app.db.supabase_client import supabase
from app.constants import Tables, Messages
from app.core.logger import logger
from app.utils.exceptions import NotFoundException, DatabaseException


async def get_all_branches() -> List[Dict[str, Any]]:
    """
    Fetch all branches from the database.
    Returns a list of branch records.
    """
    try:
        response = supabase.table(Tables.BRANCHES).select("*").execute()
        branches = response.data

        if not branches:
            logger.info("No branches found in database")
            return []

        logger.info(f"Fetched {len(branches)} branches")
        return branches

    except Exception as e:
        logger.error(f"Failed to fetch branches: {e}")
        raise DatabaseException(message="Failed to retrieve branches.")


async def get_branch_timing(city: str) -> Dict[str, Any]:
    """
    Fetch opening/closing times for a specific branch city.

    Args:
        city: City name (already validated by dependency).

    Returns:
        Dict with city, open_time, close_time.

    Raises:
        NotFoundException: If no branch exists for the given city.
    """
    try:
        response = (
            supabase.table(Tables.BRANCHES)
            .select("city, open_time, close_time")
            .ilike("city", city)
            .limit(1)
            .execute()
        )

        if not response.data:
            raise NotFoundException(message=Messages.BRANCH_NOT_FOUND)

        branch = response.data[0]
        logger.info(f"Branch timing retrieved for {city}")
        return branch

    except NotFoundException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch branch timing for {city}: {e}")
        raise DatabaseException(message="Failed to retrieve branch timing.")
