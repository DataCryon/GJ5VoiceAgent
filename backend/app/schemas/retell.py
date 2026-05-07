"""
GJ 5 Fashion — Retell AI Schemas
===================================
Request/response schemas for Retell AI webhook and function-calling payloads.
Based on Retell AI's official API specification.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


# ====================================================================
# RETELL AI → YOUR BACKEND (Incoming Payloads)
# ====================================================================

# ── Webhook Event Payloads ────────────────────────────────────────

class RetellCallObject(BaseModel):
    """
    The Retell 'call' object sent with every webhook event.
    Contains metadata about the call in progress or completed.
    """

    call_id: str = Field(..., description="Unique identifier for the call")
    agent_id: Optional[str] = Field(None, description="Retell agent ID")
    call_type: Optional[str] = Field(None, description="web_call, phone_call, etc.")
    from_number: Optional[str] = Field(None, description="Caller's phone number")
    to_number: Optional[str] = Field(None, description="Called number")
    direction: Optional[str] = Field(None, description="inbound or outbound")
    call_status: Optional[str] = Field(None, description="registered, ongoing, ended, error")
    start_timestamp: Optional[int] = Field(None, description="Call start epoch ms")
    end_timestamp: Optional[int] = Field(None, description="Call end epoch ms")
    duration_ms: Optional[int] = Field(None, description="Call duration in milliseconds")
    transcript: Optional[str] = Field(None, description="Full conversation transcript")
    recording_url: Optional[str] = Field(None, description="URL to call recording")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata passed at call creation")
    retell_llm_dynamic_variables: Optional[Dict[str, Any]] = Field(None, description="Dynamic vars for the LLM")


class RetellCallAnalysis(BaseModel):
    """Post-call analysis data, only present in 'call_analyzed' events."""

    call_summary: Optional[str] = Field(None, description="AI-generated call summary")
    user_sentiment: Optional[str] = Field(None, description="positive, neutral, negative")
    call_successful: Optional[bool] = Field(None, description="Whether the call achieved its objective")
    custom_analysis_data: Optional[Dict[str, Any]] = Field(None, description="Custom analysis fields")


class RetellWebhookPayload(BaseModel):
    """
    Payload sent by Retell AI to your webhook endpoint.
    Triggered for call_started, call_ended, and call_analyzed events.
    """

    event: str = Field(
        ...,
        description="Event type: call_started, call_ended, call_analyzed",
    )
    call: RetellCallObject = Field(..., description="The call object with full details")
    call_analysis: Optional[RetellCallAnalysis] = Field(
        None,
        description="Post-call analysis (only in call_analyzed events)",
    )


# ── Function/Tool Calling Payloads ────────────────────────────────

class RetellFunctionCallPayload(BaseModel):
    """
    Payload sent by Retell AI when the voice agent invokes a custom function/tool.
    Your backend receives this, executes the logic, and returns a result.
    """

    name: str = Field(
        ...,
        description="Name of the function to execute (e.g. 'check_size', 'save_lead')",
    )
    args: Dict[str, Any] = Field(
        default_factory=dict,
        description="Arguments extracted by the LLM from the conversation",
    )
    call: Optional[RetellCallObject] = Field(
        None,
        description="Call context (omitted if 'args only' mode is enabled)",
    )


# ====================================================================
# YOUR BACKEND → RETELL AI (Outgoing Responses)
# ====================================================================

class RetellFunctionCallResponse(BaseModel):
    """
    Response your backend sends back to Retell AI after executing a function.
    The 'result' field is spoken back to the user by the voice agent.
    """

    result: str = Field(
        ...,
        description="Human-readable result the AI agent will speak to the caller",
    )


class RetellWebhookResponse(BaseModel):
    """Simple acknowledgment response for webhook events."""

    status: str = Field(default="ok")


# ====================================================================
# RETELL AI TOOL DEFINITIONS (for Retell Dashboard configuration)
# ====================================================================

class RetellToolParameter(BaseModel):
    """Schema for a single parameter of a Retell tool."""

    type: str = Field(..., description="JSON Schema type: string, number, boolean")
    description: str = Field(..., description="Description shown to the LLM")


class RetellToolDefinition(BaseModel):
    """
    Complete tool definition to register in Retell AI Dashboard.
    Maps directly to what your backend can handle.
    """

    name: str = Field(..., description="Function name (must match your handler)")
    description: str = Field(..., description="When should the AI call this function")
    url: str = Field(..., description="Your backend endpoint URL (HTTPS)")
    parameters: Dict[str, Any] = Field(
        ..., description="JSON Schema defining the function parameters"
    )
