"""
GJ 5 Fashion — Lead Routes
=============================
REST endpoints for capturing customer leads from the voice AI agent.
"""

from fastapi import APIRouter

from app.services import lead_service
from app.schemas.request import SaveLeadRequest
from app.schemas.response import APIResponse
from app.utils.response_formatter import success_response
from app.constants import Messages

router = APIRouter()


@router.post(
    "/save-lead",
    response_model=APIResponse,
    status_code=201,
    summary="Save a customer lead",
    description="Captures a new customer lead from the voice AI conversation.",
)
async def save_lead(lead: SaveLeadRequest):
    """Save a new customer lead."""
    saved = await lead_service.save_lead(lead)
    return success_response(
        message=Messages.LEAD_SAVED,
        data={
            "customer_name": saved["customer_name"],
            "phone": saved["phone"],
        },
    )
