"""
GJ 5 Fashion — Call Management Schemas
=========================================
Request/response schemas for outbound call creation and call management.
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


# ====================================================================
# OUTBOUND PHONE CALL
# ====================================================================

class CreatePhoneCallRequest(BaseModel):
    """Request to initiate an outbound phone call via Retell AI."""

    to_number: str = Field(
        ...,
        min_length=10,
        max_length=15,
        description="Destination phone number in E.164 format",
        examples=["+919876543210"],
    )
    from_number: Optional[str] = Field(
        None,
        description="Override the default Retell phone number",
    )
    agent_id: Optional[str] = Field(
        None,
        description="Override the default Retell agent ID",
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Custom metadata to attach to the call (e.g. customer_id, branch)",
        examples=[{"customer_id": "12345", "source": "crm"}],
    )
    dynamic_variables: Optional[Dict[str, str]] = Field(
        None,
        description="Variables injected into the AI agent's prompt (must be strings)",
        examples=[{"customer_name": "Rajesh", "appointment_date": "2026-02-15"}],
    )


class CreatePhoneCallResponse(BaseModel):
    """Response after creating an outbound phone call."""

    call_id: str
    call_type: str = "phone_call"
    direction: str = "outbound"
    from_number: str
    to_number: str
    agent_id: str
    status: str


# ====================================================================
# WEB CALL (Browser-based calling)
# ====================================================================

class CreateWebCallRequest(BaseModel):
    """Request to create a web call for the frontend widget."""

    agent_id: Optional[str] = Field(
        None,
        description="Override the default Retell agent ID",
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Custom metadata for tracking",
        examples=[{"page": "contact_us", "user_id": "abc123"}],
    )
    dynamic_variables: Optional[Dict[str, str]] = Field(
        None,
        description="Variables injected into the AI prompt",
        examples=[{"customer_name": "Priya", "branch_city": "Ahmedabad"}],
    )


class CreateWebCallResponse(BaseModel):
    """Response with access_token for the frontend SDK."""

    call_id: str
    access_token: str = Field(
        ...,
        description="Token for retell-client-js-sdk startCall(). Expires in 30 seconds.",
    )
    call_type: str = "web_call"
    agent_id: str


# ====================================================================
# CALL DETAILS & HISTORY
# ====================================================================

class CallDetailResponse(BaseModel):
    """Detailed information about a single call."""

    call_id: str
    call_type: Optional[str] = None
    direction: Optional[str] = None
    call_status: Optional[str] = None
    from_number: Optional[str] = None
    to_number: Optional[str] = None
    agent_id: Optional[str] = None
    start_timestamp: Optional[int] = None
    end_timestamp: Optional[int] = None
    duration_ms: Optional[int] = None
    transcript: Optional[str] = None
    recording_url: Optional[str] = None
    call_analysis: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


class CallSummary(BaseModel):
    """Brief call info for list views."""

    call_id: str
    call_type: Optional[str] = None
    direction: Optional[str] = None
    call_status: Optional[str] = None
    from_number: Optional[str] = None
    to_number: Optional[str] = None
    duration_ms: Optional[int] = None
    start_timestamp: Optional[int] = None


class CallListResponse(BaseModel):
    """Paginated list of calls."""

    total: int
    calls: list[CallSummary]
