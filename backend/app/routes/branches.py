"""
GJ 5 Fashion — Branch Routes
===============================
REST endpoints for branch-related queries.
Routes only handle request/response — all logic is in services.
"""

from fastapi import APIRouter, Depends, Query

from app.services import branch_service
from app.schemas.response import APIResponse
from app.utils.response_formatter import success_response
from app.constants import Messages
from app.dependencies.validators import validate_city

router = APIRouter()


@router.get(
    "/branches",
    response_model=APIResponse,
    summary="Get all branches",
    description="Returns a list of all GJ 5 Fashion store branches with address and contact details.",
)
async def get_branches():
    """Fetch all store branches."""
    branches = await branch_service.get_all_branches()
    return success_response(
        message=Messages.BRANCHES_FETCHED,
        data=branches,
    )


@router.get(
    "/branch-timing",
    response_model=APIResponse,
    summary="Get branch timing by city",
    description="Returns opening and closing times for a specific branch city.",
)
async def get_branch_timing(city: str = Depends(validate_city)):
    """Fetch branch timing for a specific city."""
    timing = await branch_service.get_branch_timing(city)
    return success_response(
        message=Messages.BRANCH_TIMING_FETCHED,
        data=timing,
    )
