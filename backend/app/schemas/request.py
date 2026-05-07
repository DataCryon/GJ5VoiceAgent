"""
GJ 5 Fashion — Request Schemas
================================
Schemas for validating incoming API request payloads.
Separated from internal models to decouple API surface from DB structure.
"""

from typing import Optional
from pydantic import BaseModel, Field


# ── Save Lead Request ─────────────────────────────────────────────
class SaveLeadRequest(BaseModel):
    """Payload for saving a new customer lead."""

    customer_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Customer full name",
        examples=["Rajesh Sharma"],
    )
    phone: str = Field(
        ...,
        min_length=10,
        max_length=15,
        description="Customer phone number with country code",
        examples=["+919876543210"],
    )
    budget: Optional[str] = Field(
        None,
        description="Customer budget range",
        examples=["20000-30000"],
    )
    wedding_date: Optional[str] = Field(
        None,
        description="Wedding date in readable format",
        examples=["2026-02-14"],
    )


# ── Book Appointment Request ──────────────────────────────────────
class BookAppointmentRequest(BaseModel):
    """Payload for booking a store visit appointment."""

    customer_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Customer full name",
        examples=["Priya Patel"],
    )
    phone: str = Field(
        ...,
        min_length=10,
        max_length=15,
        description="Customer phone number with country code",
        examples=["+919876543210"],
    )
    branch_city: str = Field(
        ...,
        description="Branch city for the appointment",
        examples=["Ahmedabad"],
    )
    appointment_date: str = Field(
        ...,
        description="Preferred date (YYYY-MM-DD)",
        examples=["2026-02-15"],
    )
    appointment_time: str = Field(
        ...,
        description="Preferred time slot",
        examples=["3:00 PM"],
    )
    notes: Optional[str] = Field(
        None,
        max_length=500,
        description="Additional notes",
        examples=["Looking for red bridal lehenga"],
    )
