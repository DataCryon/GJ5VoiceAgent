"""
GJ 5 Fashion — Pydantic Models
================================
Internal data models representing database entities.
These mirror the Supabase table structures.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID


# ── Branch Model ───────────────────────────────────────────────────
class Branch(BaseModel):
    """Represents a physical store branch."""

    id: Optional[UUID] = None
    city: str = Field(..., description="City where the branch is located")
    address: str = Field(..., description="Full street address")
    open_time: str = Field(..., description="Opening time (e.g. '10:00 AM')")
    close_time: str = Field(..., description="Closing time (e.g. '9:00 PM')")
    phone: str = Field(..., description="Branch contact number")
    created_at: Optional[datetime] = None


# ── Collection Model ──────────────────────────────────────────────
class Collection(BaseModel):
    """Represents a clothing collection category with pricing."""

    id: Optional[UUID] = None
    category: str = Field(..., description="Category name (e.g. 'Sherwani')")
    starting_price: int = Field(..., ge=0, description="Starting price in INR")
    available: bool = Field(default=True, description="Whether the collection is available")
    created_at: Optional[datetime] = None


# ── Inventory Model ───────────────────────────────────────────────
class Inventory(BaseModel):
    """Represents size availability for a specific category."""

    id: Optional[UUID] = None
    category: str = Field(..., description="Category name")
    size: str = Field(..., description="Size (e.g. 'XL', 'Free Size')")
    available: bool = Field(default=True, description="Whether this size is in stock")
    created_at: Optional[datetime] = None


# ── Lead Model ────────────────────────────────────────────────────
class Lead(BaseModel):
    """Represents a potential customer lead captured via voice AI."""

    id: Optional[UUID] = None
    customer_name: Optional[str] = Field(None, description="Customer full name")
    phone: Optional[str] = Field(None, description="Customer phone number")
    budget: Optional[str] = Field(None, description="Customer budget range")
    wedding_date: Optional[str] = Field(None, description="Wedding date")
    created_at: Optional[datetime] = None


# ── Appointment Model ────────────────────────────────────────────
class Appointment(BaseModel):
    """Represents a booked store visit appointment."""

    id: Optional[UUID] = None
    customer_name: str = Field(..., description="Customer full name")
    phone: str = Field(..., description="Customer phone number")
    branch_city: str = Field(..., description="Branch city for the visit")
    appointment_date: str = Field(..., description="Preferred date for the visit")
    appointment_time: str = Field(..., description="Preferred time slot")
    notes: Optional[str] = Field(None, description="Additional notes or preferences")
    status: str = Field(default="scheduled", description="Appointment status")
    created_at: Optional[datetime] = None
