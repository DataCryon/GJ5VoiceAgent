"""
GJ 5 Fashion — Application Constants
======================================
Centralized constants to avoid magic strings throughout the codebase.
"""

# ── Supported Branch Cities ────────────────────────────────────────
SUPPORTED_CITIES = ["Ahmedabad", "Surat", "Rajkot"]

# ── Collection Categories ─────────────────────────────────────────
SUPPORTED_CATEGORIES = ["Sherwani", "Bridal Lehenga", "Kurta", "Indo Western"]

# ── Sizes ──────────────────────────────────────────────────────────
SUPPORTED_SIZES = ["S", "M", "L", "XL", "XXL", "Free Size"]

# ── Default Business Timings ──────────────────────────────────────
DEFAULT_OPEN_TIME = "10:00 AM"
DEFAULT_CLOSE_TIME = "9:00 PM"

# ── API Response Messages ─────────────────────────────────────────
class Messages:
    """Standard API response messages."""

    # Success
    BRANCHES_FETCHED = "Branches retrieved successfully."
    BRANCH_TIMING_FETCHED = "Branch timing retrieved successfully."
    COLLECTION_PRICE_FETCHED = "Collection price retrieved successfully."
    SIZE_CHECKED = "Size availability checked successfully."
    LEAD_SAVED = "Lead saved successfully."
    APPOINTMENT_BOOKED = "Appointment booked successfully."

    # Errors
    BRANCH_NOT_FOUND = "No branch found for the specified city."
    CATEGORY_NOT_FOUND = "No collection found for the specified category."
    SIZE_NOT_AVAILABLE = "The requested size is currently not available."
    INVALID_PHONE = "Invalid phone number format."
    INVALID_CITY = "Unsupported city. Available cities: {cities}"
    INVALID_CATEGORY = "Unsupported category. Available categories: {categories}"
    INTERNAL_ERROR = "An internal server error occurred. Please try again later."
    VALIDATION_ERROR = "Request validation failed."


# ── Supabase Table Names ──────────────────────────────────────────
class Tables:
    """Database table name constants."""

    BRANCHES = "branches"
    COLLECTIONS = "collections"
    INVENTORY = "inventory"
    LEADS = "leads"
    APPOINTMENTS = "appointments"
