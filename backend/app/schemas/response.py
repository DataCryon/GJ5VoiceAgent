"""
GJ 5 Fashion — Response Schemas
=================================
Standardized API response wrappers for consistent output format.
"""

from typing import Any, Optional, List
from pydantic import BaseModel, Field


# ── Standard API Response ─────────────────────────────────────────
class APIResponse(BaseModel):
    """
    Unified API response envelope.
    Every endpoint returns data wrapped in this structure.
    """

    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(..., description="Human-readable status message")
    data: Optional[Any] = Field(None, description="Response payload")


# ── Branch Responses ──────────────────────────────────────────────
class BranchResponse(BaseModel):
    """Individual branch details."""

    city: str
    address: str
    open_time: str
    close_time: str
    phone: str


class BranchTimingResponse(BaseModel):
    """Branch timing for a specific city."""

    city: str
    open_time: str
    close_time: str


# ── Collection Responses ──────────────────────────────────────────
class CollectionPriceResponse(BaseModel):
    """Price details for a collection category."""

    category: str
    starting_price: int
    available: bool


# ── Inventory Responses ──────────────────────────────────────────
class SizeAvailabilityResponse(BaseModel):
    """Size availability check result."""

    category: str
    size: str
    available: bool


# ── Lead Responses ────────────────────────────────────────────────
class LeadSavedResponse(BaseModel):
    """Confirmation after saving a lead."""

    customer_name: str
    phone: str


# ── Appointment Responses ─────────────────────────────────────────
class AppointmentBookedResponse(BaseModel):
    """Confirmation after booking an appointment."""

    customer_name: str
    phone: str
    branch_city: str
    appointment_date: str
    appointment_time: str
    status: str = "scheduled"
