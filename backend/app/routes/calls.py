"""
GJ 5 Fashion — Call Management Routes
========================================
Endpoints for outbound call creation, web call creation, and call history.

These are OUTBOUND APIs — your backend calls Retell AI's API.
(The /retell/webhook and /retell/function-call routes handle INBOUND from Retell.)

Endpoints:
    POST /calls/phone         — Create an outbound phone call
    POST /calls/web           — Create a web call (returns access_token for frontend)
    GET  /calls/{call_id}     — Get details of a specific call
    GET  /calls               — List recent calls
"""

from fastapi import APIRouter, Query

from app.services import retell_api_client
from app.schemas.calls import (
    CreatePhoneCallRequest,
    CreatePhoneCallResponse,
    CreateWebCallRequest,
    CreateWebCallResponse,
    CallDetailResponse,
    CallListResponse,
)
from app.schemas.response import APIResponse
from app.utils.response_formatter import success_response
from app.core.logger import logger

router = APIRouter()


# ====================================================================
# OUTBOUND PHONE CALL
# ====================================================================

@router.post(
    "/calls/phone",
    response_model=APIResponse,
    status_code=201,
    summary="Create outbound phone call",
    description=(
        "Initiates an outbound phone call through Retell AI. "
        "Requires a configured Retell phone number and agent. "
        "Use this for follow-up calls, appointment reminders, or proactive outreach."
    ),
)
async def create_phone_call(request: CreatePhoneCallRequest):
    """Initiate an outbound AI-powered phone call."""
    result = await retell_api_client.create_phone_call(
        to_number=request.to_number,
        from_number=request.from_number,
        agent_id=request.agent_id,
        metadata=request.metadata,
        dynamic_variables=request.dynamic_variables,
    )
    return success_response(
        message="Outbound phone call initiated successfully.",
        data=result,
    )


# ====================================================================
# WEB CALL (Browser-based)
# ====================================================================

@router.post(
    "/calls/web",
    response_model=APIResponse,
    status_code=201,
    summary="Create web call",
    description=(
        "Creates a web call and returns an access_token for the frontend. "
        "The frontend uses retell-client-js-sdk to start the call: "
        "retellWebClient.startCall({ accessToken: '...' }). "
        "Token expires in 30 seconds."
    ),
)
async def create_web_call(request: CreateWebCallRequest):
    """Create a web call for the browser-based voice widget."""
    result = await retell_api_client.create_web_call(
        agent_id=request.agent_id,
        metadata=request.metadata,
        dynamic_variables=request.dynamic_variables,
    )
    return success_response(
        message="Web call created. Use the access_token with the frontend SDK.",
        data=result,
    )


# ====================================================================
# CALL DETAILS
# ====================================================================

@router.get(
    "/calls/{call_id}",
    response_model=APIResponse,
    summary="Get call details",
    description=(
        "Retrieves full details of a specific call including transcript, "
        "recording URL, duration, and post-call analysis."
    ),
)
async def get_call_details(call_id: str):
    """Fetch detailed information about a specific call."""
    result = await retell_api_client.get_call(call_id)
    return success_response(
        message="Call details retrieved successfully.",
        data=result,
    )


# ====================================================================
# CALL HISTORY
# ====================================================================

@router.get(
    "/calls",
    response_model=APIResponse,
    summary="List recent calls",
    description="Returns a paginated list of recent calls with summary info.",
)
async def list_calls(
    limit: int = Query(default=20, ge=1, le=100, description="Max calls to return"),
    sort_order: str = Query(
        default="descending",
        description="Sort by creation time: 'ascending' or 'descending'",
    ),
):
    """List recent calls from your Retell account."""
    result = await retell_api_client.list_calls(
        limit=limit,
        sort_order=sort_order,
    )
    return success_response(
        message=f"Retrieved {result['total']} calls.",
        data=result,
    )
