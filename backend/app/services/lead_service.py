"""
GJ 5 Fashion — Lead Service
==============================
Business logic for capturing and saving customer leads.
"""

from typing import Dict, Any

from app.db.supabase_client import supabase
from app.constants import Tables, Messages
from app.core.logger import logger
from app.utils.exceptions import DatabaseException, ValidationException
from app.utils.phone_validator import validate_phone, format_phone
from app.schemas.request import SaveLeadRequest


async def save_lead(lead_data: SaveLeadRequest) -> Dict[str, Any]:
    """
    Validate and save a new customer lead.

    Args:
        lead_data: Validated request payload.

    Returns:
        Dict with saved lead details.

    Raises:
        ValidationException: If the phone number is invalid.
        DatabaseException: If the insert fails.
    """
    # Validate phone number
    if not validate_phone(lead_data.phone):
        raise ValidationException(message=Messages.INVALID_PHONE)

    # Normalize phone to E.164
    formatted_phone = format_phone(lead_data.phone) or lead_data.phone

    try:
        insert_data = {
            "customer_name": lead_data.customer_name.strip(),
            "phone": formatted_phone,
            "budget": lead_data.budget,
            "wedding_date": lead_data.wedding_date,
        }

        response = (
            supabase.table(Tables.LEADS)
            .insert(insert_data)
            .execute()
        )

        if not response.data:
            raise DatabaseException(message="Failed to save lead.")

        saved_lead = response.data[0]
        logger.info(
            f"Lead saved: {saved_lead['customer_name']} ({saved_lead['phone']})"
        )
        return saved_lead

    except (ValidationException, DatabaseException):
        raise
    except Exception as e:
        logger.error(f"Failed to save lead: {e}")
        raise DatabaseException(message="Failed to save lead.")
