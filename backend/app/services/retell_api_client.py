"""
GJ 5 Fashion — Retell AI API Client
======================================
Async client for making outbound requests TO Retell AI's API.
Handles: creating phone calls, web calls, and retrieving call details.

This is the OUTBOUND direction (your backend → Retell API).
The webhook/function-call routes handle the INBOUND direction (Retell → your backend).
"""

from typing import Optional, Dict, Any
from retell import AsyncRetell

from app.core.config import settings
from app.core.logger import logger


def _create_retell_client() -> Optional[AsyncRetell]:
    """
    Initialize the async Retell SDK client.
    Returns None if RETELL_API_KEY is not configured.
    """
    if not settings.RETELL_API_KEY:
        logger.warning(
            "⚠️  RETELL_API_KEY not set — outbound call features disabled"
        )
        return None

    client = AsyncRetell(api_key=settings.RETELL_API_KEY)
    logger.info("✅ Retell AI async client initialized")
    return client


# Singleton Retell client (None if key not configured)
retell_client: Optional[AsyncRetell] = _create_retell_client()


# ====================================================================
# OUTBOUND PHONE CALLS
# ====================================================================

async def create_phone_call(
    to_number: str,
    from_number: Optional[str] = None,
    agent_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
    dynamic_variables: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Initiate an outbound phone call via Retell AI.

    Args:
        to_number: Destination phone number (E.164 format).
        from_number: Your Retell-managed phone number. Defaults to RETELL_FROM_NUMBER.
        agent_id: Retell agent ID. Defaults to RETELL_AGENT_ID.
        metadata: Custom metadata to attach to the call.
        dynamic_variables: Variables injected into the AI agent's prompt.

    Returns:
        Dict with call_id, status, and other call details.
    """
    if not retell_client:
        raise ValueError("Retell AI client not configured. Set RETELL_API_KEY in .env")

    resolved_from = from_number or settings.RETELL_FROM_NUMBER
    resolved_agent = agent_id or settings.RETELL_AGENT_ID

    if not resolved_from:
        raise ValueError("No from_number provided and RETELL_FROM_NUMBER not set in .env")
    if not resolved_agent:
        raise ValueError("No agent_id provided and RETELL_AGENT_ID not set in .env")

    logger.info(
        f"📞 Creating outbound phone call: {resolved_from} → {to_number} "
        f"| Agent: {resolved_agent}"
    )

    # Build kwargs — only include optional params if provided
    call_kwargs: Dict[str, Any] = {
        "from_number": resolved_from,
        "to_number": to_number,
    }

    if resolved_agent:
        call_kwargs["override_agent_id"] = resolved_agent

    if metadata:
        call_kwargs["metadata"] = metadata

    if dynamic_variables:
        call_kwargs["retell_llm_dynamic_variables"] = dynamic_variables

    response = await retell_client.call.create_phone_call(**call_kwargs)

    result = {
        "call_id": response.call_id,
        "call_type": "phone_call",
        "direction": "outbound",
        "from_number": resolved_from,
        "to_number": to_number,
        "agent_id": resolved_agent,
        "status": getattr(response, "call_status", "initiated"),
    }

    logger.info(f"✅ Outbound call created: {result['call_id']}")
    return result


# ====================================================================
# WEB CALLS (for website widget / browser-based calling)
# ====================================================================

async def create_web_call(
    agent_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
    dynamic_variables: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Create a web call and return an access_token for the frontend SDK.

    The frontend uses retell-client-js-sdk to start the call:
        retellWebClient.startCall({ accessToken: "..." })

    Args:
        agent_id: Retell agent ID. Defaults to RETELL_AGENT_ID.
        metadata: Custom metadata for tracking.
        dynamic_variables: Variables injected into the AI prompt.

    Returns:
        Dict with call_id, access_token, and agent_id.
    """
    if not retell_client:
        raise ValueError("Retell AI client not configured. Set RETELL_API_KEY in .env")

    resolved_agent = agent_id or settings.RETELL_AGENT_ID

    if not resolved_agent:
        raise ValueError("No agent_id provided and RETELL_AGENT_ID not set in .env")

    logger.info(f"🌐 Creating web call | Agent: {resolved_agent}")

    call_kwargs: Dict[str, Any] = {
        "agent_id": resolved_agent,
    }

    if metadata:
        call_kwargs["metadata"] = metadata

    if dynamic_variables:
        call_kwargs["retell_llm_dynamic_variables"] = dynamic_variables

    response = await retell_client.call.create_web_call(**call_kwargs)

    result = {
        "call_id": response.call_id,
        "access_token": response.access_token,
        "call_type": "web_call",
        "agent_id": resolved_agent,
    }

    logger.info(f"✅ Web call created: {result['call_id']}")
    return result


# ====================================================================
# CALL MANAGEMENT
# ====================================================================

async def get_call(call_id: str) -> Dict[str, Any]:
    """
    Retrieve details of a specific call by ID.

    Args:
        call_id: The Retell call ID.

    Returns:
        Full call object with transcript, duration, status, etc.
    """
    if not retell_client:
        raise ValueError("Retell AI client not configured. Set RETELL_API_KEY in .env")

    logger.info(f"🔍 Fetching call details: {call_id}")
    response = await retell_client.call.retrieve(call_id)

    return {
        "call_id": response.call_id,
        "call_type": getattr(response, "call_type", None),
        "direction": getattr(response, "direction", None),
        "call_status": getattr(response, "call_status", None),
        "from_number": getattr(response, "from_number", None),
        "to_number": getattr(response, "to_number", None),
        "agent_id": getattr(response, "agent_id", None),
        "start_timestamp": getattr(response, "start_timestamp", None),
        "end_timestamp": getattr(response, "end_timestamp", None),
        "duration_ms": getattr(response, "duration_ms", None),
        "transcript": getattr(response, "transcript", None),
        "recording_url": getattr(response, "recording_url", None),
        "call_analysis": getattr(response, "call_analysis", None),
        "metadata": getattr(response, "metadata", None),
    }


async def list_calls(
    limit: int = 20,
    sort_order: str = "descending",
) -> Dict[str, Any]:
    """
    List recent calls from your Retell account.

    Args:
        limit: Max number of calls to return (default 20).
        sort_order: 'ascending' or 'descending' by creation time.

    Returns:
        List of call summaries.
    """
    if not retell_client:
        raise ValueError("Retell AI client not configured. Set RETELL_API_KEY in .env")

    logger.info(f"📋 Listing calls (limit={limit}, order={sort_order})")
    response = await retell_client.call.list(
        limit=limit,
        sort_order=sort_order,
    )

    calls = []
    for call in response:
        calls.append({
            "call_id": call.call_id,
            "call_type": getattr(call, "call_type", None),
            "direction": getattr(call, "direction", None),
            "call_status": getattr(call, "call_status", None),
            "from_number": getattr(call, "from_number", None),
            "to_number": getattr(call, "to_number", None),
            "duration_ms": getattr(call, "duration_ms", None),
            "start_timestamp": getattr(call, "start_timestamp", None),
        })

    return {
        "total": len(calls),
        "calls": calls,
    }
