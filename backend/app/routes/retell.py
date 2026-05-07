"""
GJ 5 Fashion — Retell AI Routes
==================================
Webhook and function-calling endpoints consumed by Retell AI.

Endpoints:
    POST /retell/webhook        — Receives call lifecycle events
    POST /retell/function-call  — Receives tool/function invocations from the AI agent
    GET  /retell/tools          — Returns tool definitions for Retell Dashboard setup
"""

import json
from fastapi import APIRouter, Request, Depends

from app.services import retell_service
from app.schemas.retell import (
    RetellWebhookPayload,
    RetellFunctionCallPayload,
    RetellFunctionCallResponse,
    RetellWebhookResponse,
)
from app.dependencies.retell_auth import verify_retell_signature
from app.core.config import settings
from app.core.logger import logger

router = APIRouter()


# ====================================================================
# WEBHOOK ENDPOINT — Call Lifecycle Events
# ====================================================================

@router.post(
    "/webhook",
    response_model=RetellWebhookResponse,
    summary="Retell AI webhook receiver",
    description=(
        "Receives call lifecycle events from Retell AI: "
        "call_started, call_ended, call_analyzed. "
        "Must return 200 within 10 seconds."
    ),
)
async def retell_webhook(
    request: Request,
    raw_body: bytes = Depends(verify_retell_signature),
):
    """
    Handle incoming Retell AI webhook events.
    Signature is verified before this handler executes.
    """
    payload_dict = json.loads(raw_body)
    payload = RetellWebhookPayload(**payload_dict)

    result = await retell_service.handle_webhook_event(payload)
    return result


# ====================================================================
# FUNCTION CALL ENDPOINT — AI Tool Invocations
# ====================================================================

@router.post(
    "/function-call",
    response_model=RetellFunctionCallResponse,
    summary="Retell AI function call handler",
    description=(
        "Receives function/tool calls from the Retell AI voice agent. "
        "Dispatches to the appropriate service and returns a spoken response."
    ),
)
async def retell_function_call(
    request: Request,
    raw_body: bytes = Depends(verify_retell_signature),
):
    """
    Handle incoming Retell AI function calls.
    The AI agent decides which function to call based on conversation context.
    """
    payload_dict = json.loads(raw_body)
    payload = RetellFunctionCallPayload(**payload_dict)

    result_text = await retell_service.handle_function_call(payload)

    return RetellFunctionCallResponse(result=result_text)


# ====================================================================
# TOOL DEFINITIONS — For Retell Dashboard Configuration
# ====================================================================

@router.get(
    "/tools",
    summary="Get Retell AI tool definitions",
    description=(
        "Returns JSON tool definitions for configuring custom functions "
        "in the Retell AI Dashboard. Copy these into your agent's tool config."
    ),
)
async def get_tool_definitions():
    """
    Return all available tool definitions that can be registered
    in the Retell AI Dashboard for this agent.
    """
    base_url = settings.RETELL_FUNCTION_CALL_URL or "https://your-domain.com/api/v1/retell/function-call"

    tools = [
        {
            "name": "get_branches",
            "description": (
                "Retrieves all GJ 5 Fashion store branch locations with addresses and contact numbers. "
                "Call this when the customer asks about store locations or where to visit."
            ),
            "url": base_url,
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "get_branch_timing",
            "description": (
                "Gets the opening and closing times for a specific branch. "
                "Call this when the customer asks about store hours or when a branch is open."
            ),
            "url": base_url,
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city name of the branch (e.g. 'Ahmedabad', 'Surat', 'Rajkot')",
                    }
                },
                "required": ["city"],
            },
        },
        {
            "name": "get_collection_price",
            "description": (
                "Gets the starting price for a specific clothing category. "
                "Call this when the customer asks about prices or costs of sherwanis, lehengas, kurtas, etc."
            ),
            "url": base_url,
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "The clothing category (e.g. 'Sherwani', 'Bridal Lehenga', 'Kurta', 'Indo Western')",
                    }
                },
                "required": ["category"],
            },
        },
        {
            "name": "check_size",
            "description": (
                "Checks whether a specific size is available in stock for a clothing category. "
                "Call this when the customer asks if a particular size is available."
            ),
            "url": base_url,
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "The clothing category (e.g. 'Sherwani', 'Bridal Lehenga')",
                    },
                    "size": {
                        "type": "string",
                        "description": "The size to check (e.g. 'S', 'M', 'L', 'XL', 'XXL', 'Free Size')",
                    },
                },
                "required": ["category", "size"],
            },
        },
        {
            "name": "save_lead",
            "description": (
                "Saves the customer's contact details as a lead for follow-up. "
                "Call this when the customer provides their name and phone number, "
                "or when they express interest and want to be contacted later."
            ),
            "url": base_url,
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {
                        "type": "string",
                        "description": "The customer's full name",
                    },
                    "phone": {
                        "type": "string",
                        "description": "The customer's phone number with country code",
                    },
                    "budget": {
                        "type": "string",
                        "description": "The customer's budget range (optional)",
                    },
                    "wedding_date": {
                        "type": "string",
                        "description": "The customer's wedding date (optional)",
                    },
                },
                "required": ["customer_name", "phone"],
            },
        },
        {
            "name": "book_appointment",
            "description": (
                "Books a store visit appointment for the customer. "
                "Call this when the customer wants to schedule a visit to try on clothes. "
                "You need their name, phone, preferred branch city, date, and time."
            ),
            "url": base_url,
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {
                        "type": "string",
                        "description": "The customer's full name",
                    },
                    "phone": {
                        "type": "string",
                        "description": "The customer's phone number with country code",
                    },
                    "branch_city": {
                        "type": "string",
                        "description": "The city for the appointment (Ahmedabad, Surat, or Rajkot)",
                    },
                    "appointment_date": {
                        "type": "string",
                        "description": "Preferred appointment date in YYYY-MM-DD format",
                    },
                    "appointment_time": {
                        "type": "string",
                        "description": "Preferred time slot (e.g. '3:00 PM')",
                    },
                    "notes": {
                        "type": "string",
                        "description": "Any additional preferences or notes (optional)",
                    },
                },
                "required": ["customer_name", "phone", "branch_city", "appointment_date", "appointment_time"],
            },
        },
    ]

    return {
        "agent": "GJ 5 Fashion Voice AI Receptionist",
        "total_tools": len(tools),
        "function_call_endpoint": base_url,
        "tools": tools,
    }
