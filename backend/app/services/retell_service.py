"""
GJ 5 Fashion — Retell AI Service
===================================
Business logic for handling Retell AI interactions:
  - Processing webhook lifecycle events (call_started, call_ended, call_analyzed)
  - Dispatching function/tool calls to the appropriate service
  - Generating human-readable responses for the voice agent
"""

from typing import Dict, Any

from app.core.logger import logger
from app.constants import Messages, SUPPORTED_CITIES, SUPPORTED_CATEGORIES
from app.services import branch_service, collection_service, inventory_service, lead_service, appointment_service
from app.schemas.request import SaveLeadRequest, BookAppointmentRequest
from app.schemas.retell import (
    RetellWebhookPayload,
    RetellFunctionCallPayload,
)
from app.utils.exceptions import GJ5Exception


# ====================================================================
# WEBHOOK EVENT HANDLERS
# ====================================================================

async def handle_webhook_event(payload: RetellWebhookPayload) -> Dict[str, str]:
    """
    Process Retell AI webhook lifecycle events.

    Events:
        - call_started:  Log the incoming call
        - call_ended:    Save call metadata / transcript
        - call_analyzed: Process AI-generated call summary & sentiment
    """
    event = payload.event
    call = payload.call

    logger.info(f"📞 Retell webhook event: {event} | Call ID: {call.call_id}")

    if event == "call_started":
        await _handle_call_started(call)

    elif event == "call_ended":
        await _handle_call_ended(call)

    elif event == "call_analyzed":
        await _handle_call_analyzed(payload)

    else:
        logger.warning(f"Unknown Retell webhook event: {event}")

    return {"status": "ok"}


async def _handle_call_started(call) -> None:
    """Process call_started — log and optionally store the call."""
    logger.info(
        f"📲 Call started | ID: {call.call_id} | "
        f"From: {call.from_number or 'web'} | "
        f"Direction: {call.direction or 'unknown'}"
    )
    # TODO: Optionally insert call record into a 'calls' table for tracking


async def _handle_call_ended(call) -> None:
    """Process call_ended — log duration and transcript."""
    duration_sec = round(call.duration_ms / 1000, 1) if call.duration_ms else 0
    logger.info(
        f"📴 Call ended | ID: {call.call_id} | "
        f"Duration: {duration_sec}s | "
        f"Status: {call.call_status}"
    )
    # TODO: Save transcript and recording URL to database
    if call.transcript:
        logger.debug(f"Transcript (first 200 chars): {call.transcript[:200]}")


async def _handle_call_analyzed(payload: RetellWebhookPayload) -> None:
    """Process call_analyzed — extract summary, sentiment, and success flag."""
    analysis = payload.call_analysis
    if not analysis:
        logger.warning(f"call_analyzed event without analysis data for {payload.call.call_id}")
        return

    logger.info(
        f"📊 Call analyzed | ID: {payload.call.call_id} | "
        f"Sentiment: {analysis.user_sentiment or 'unknown'} | "
        f"Successful: {analysis.call_successful}"
    )

    if analysis.call_summary:
        logger.info(f"Summary: {analysis.call_summary[:300]}")

    # TODO: Update call record in DB with analysis data
    # TODO: Trigger follow-up workflows (e.g. send WhatsApp if sentiment is negative)


# ====================================================================
# FUNCTION / TOOL CALL DISPATCHER
# ====================================================================

# Maps Retell function names to handler coroutines
FUNCTION_HANDLERS = {
    "get_branches": "_fn_get_branches",
    "get_branch_timing": "_fn_get_branch_timing",
    "get_collection_price": "_fn_get_collection_price",
    "check_size": "_fn_check_size",
    "save_lead": "_fn_save_lead",
    "book_appointment": "_fn_book_appointment",
}


async def handle_function_call(payload: RetellFunctionCallPayload) -> str:
    """
    Dispatch a Retell function call to the appropriate service.

    The function name comes from the Retell AI agent configuration.
    Args are extracted from the conversation by the LLM.

    Returns:
        A human-readable string that the voice agent will speak to the caller.
    """
    func_name = payload.name
    args = payload.args

    logger.info(f"🔧 Retell function call: {func_name} | Args: {args}")

    try:
        if func_name == "get_branches":
            return await _fn_get_branches(args)

        elif func_name == "get_branch_timing":
            return await _fn_get_branch_timing(args)

        elif func_name == "get_collection_price":
            return await _fn_get_collection_price(args)

        elif func_name == "check_size":
            return await _fn_check_size(args)

        elif func_name == "save_lead":
            return await _fn_save_lead(args)

        elif func_name == "book_appointment":
            return await _fn_book_appointment(args)

        else:
            logger.warning(f"Unknown function: {func_name}")
            return "I'm sorry, I'm unable to process that request right now."

    except GJ5Exception as e:
        logger.error(f"Function call error ({func_name}): {e.message}")
        return f"I apologize, but {e.message.lower()}"
    except Exception as e:
        logger.exception(f"Unexpected error in function call ({func_name}): {e}")
        return "I'm sorry, something went wrong on our end. Please try again."


# ====================================================================
# INDIVIDUAL FUNCTION HANDLERS
# ====================================================================

async def _fn_get_branches(args: Dict[str, Any]) -> str:
    """Return all branch locations as a spoken response."""
    branches = await branch_service.get_all_branches()

    if not branches:
        return "We currently don't have any branch information available."

    branch_list = []
    for b in branches:
        branch_list.append(f"{b['city']} at {b['address']}, contact {b['phone']}")

    return (
        f"GJ 5 Fashion has {len(branches)} branches. "
        + ". ".join(branch_list)
        + ". Would you like to know the timings for any branch?"
    )


async def _fn_get_branch_timing(args: Dict[str, Any]) -> str:
    """Return branch timing for a given city."""
    city = args.get("city", "").strip().title()

    if not city:
        return f"Which city would you like the timings for? We have branches in {', '.join(SUPPORTED_CITIES)}."

    if city not in SUPPORTED_CITIES:
        return f"We don't have a branch in {city}. Our branches are in {', '.join(SUPPORTED_CITIES)}."

    timing = await branch_service.get_branch_timing(city)
    return (
        f"Our {timing['city']} branch is open from {timing['open_time']} "
        f"to {timing['close_time']}. Would you like to book a visit?"
    )


async def _fn_get_collection_price(args: Dict[str, Any]) -> str:
    """Return starting price for a clothing category."""
    category = args.get("category", "").strip().title()

    if not category:
        return f"Which collection are you interested in? We have {', '.join(SUPPORTED_CATEGORIES)}."

    if category not in SUPPORTED_CATEGORIES:
        return f"We don't carry {category}. Our collections include {', '.join(SUPPORTED_CATEGORIES)}."

    collection = await collection_service.get_collection_price(category)
    availability = "available" if collection["available"] else "currently not available"

    return (
        f"Our {collection['category']} collection starts at ₹{collection['starting_price']:,}. "
        f"It is {availability}. Would you like to check a specific size?"
    )


async def _fn_check_size(args: Dict[str, Any]) -> str:
    """Check size availability for a category."""
    category = args.get("category", "").strip().title()
    size = args.get("size", "").strip().upper()

    if not category or not size:
        return "Could you please tell me both the category and the size you're looking for?"

    result = await inventory_service.check_size_availability(category, size)

    if result["available"]:
        return (
            f"Great news! {category} in size {size} is available in stock. "
            f"Would you like to book an appointment to try it on?"
        )
    else:
        return (
            f"I'm sorry, {category} in size {size} is currently out of stock. "
            f"Would you like me to save your details so we can notify you when it's back?"
        )


async def _fn_save_lead(args: Dict[str, Any]) -> str:
    """Save a customer lead from the conversation."""
    customer_name = args.get("customer_name", "").strip()
    phone = args.get("phone", "").strip()
    budget = args.get("budget", "")
    wedding_date = args.get("wedding_date", "")

    if not customer_name or not phone:
        return "I need your name and phone number to save your details. Could you provide those?"

    lead_data = SaveLeadRequest(
        customer_name=customer_name,
        phone=phone,
        budget=budget if budget else None,
        wedding_date=wedding_date if wedding_date else None,
    )

    await lead_service.save_lead(lead_data)
    return (
        f"Thank you, {customer_name}! I've saved your details. "
        f"Our team will reach out to you at {phone} shortly."
    )


async def _fn_book_appointment(args: Dict[str, Any]) -> str:
    """Book a store visit appointment."""
    customer_name = args.get("customer_name", "").strip()
    phone = args.get("phone", "").strip()
    branch_city = args.get("branch_city", "").strip().title()
    appointment_date = args.get("appointment_date", "").strip()
    appointment_time = args.get("appointment_time", "").strip()
    notes = args.get("notes", "")

    if not all([customer_name, phone, branch_city, appointment_date, appointment_time]):
        missing = []
        if not customer_name: missing.append("name")
        if not phone: missing.append("phone number")
        if not branch_city: missing.append("preferred branch city")
        if not appointment_date: missing.append("preferred date")
        if not appointment_time: missing.append("preferred time")
        return f"I need your {', '.join(missing)} to book the appointment."

    appointment_data = BookAppointmentRequest(
        customer_name=customer_name,
        phone=phone,
        branch_city=branch_city,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        notes=notes if notes else None,
    )

    await appointment_service.book_appointment(appointment_data)
    return (
        f"Your appointment has been booked at our {branch_city} branch on "
        f"{appointment_date} at {appointment_time}. "
        f"We look forward to seeing you, {customer_name}!"
    )
