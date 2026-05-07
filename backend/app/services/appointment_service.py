"""
GJ 5 Fashion — Appointment Service
=====================================
Business logic for booking store visit appointments.
"""

from typing import Dict, Any

from app.db.supabase_client import supabase
from app.constants import Tables, Messages, SUPPORTED_CITIES
from app.core.logger import logger
from app.utils.exceptions import (
    DatabaseException,
    ValidationException,
    BadRequestException,
)
from app.utils.phone_validator import validate_phone, format_phone
from app.utils.date_utils import is_future_date
from app.schemas.request import BookAppointmentRequest


async def book_appointment(appointment_data: BookAppointmentRequest) -> Dict[str, Any]:
    """
    Validate and book a new appointment.

    Validations performed:
        - Phone number format
        - Branch city is supported
        - Appointment date is in the future

    Args:
        appointment_data: Validated request payload.

    Returns:
        Dict with booked appointment details.

    Raises:
        ValidationException: If phone is invalid.
        BadRequestException: If city or date is invalid.
        DatabaseException: If the insert fails.
    """
    # Validate phone number
    if not validate_phone(appointment_data.phone):
        raise ValidationException(message=Messages.INVALID_PHONE)

    # Validate branch city
    normalized_city = appointment_data.branch_city.strip().title()
    if normalized_city not in SUPPORTED_CITIES:
        raise BadRequestException(
            message=Messages.INVALID_CITY.format(cities=", ".join(SUPPORTED_CITIES))
        )

    # Validate appointment date is in the future
    if not is_future_date(appointment_data.appointment_date):
        raise BadRequestException(
            message="Appointment date must be in the future."
        )

    # Normalize phone
    formatted_phone = format_phone(appointment_data.phone) or appointment_data.phone

    try:
        insert_data = {
            "customer_name": appointment_data.customer_name.strip(),
            "phone": formatted_phone,
            "branch_city": normalized_city,
            "appointment_date": appointment_data.appointment_date,
            "appointment_time": appointment_data.appointment_time,
            "notes": appointment_data.notes,
            "status": "scheduled",
        }

        response = (
            supabase.table(Tables.APPOINTMENTS)
            .insert(insert_data)
            .execute()
        )

        if not response.data:
            raise DatabaseException(message="Failed to book appointment.")

        appointment = response.data[0]
        logger.info(
            f"Appointment booked: {appointment['customer_name']} "
            f"at {normalized_city} on {appointment['appointment_date']}"
        )
        return appointment

    except (ValidationException, BadRequestException, DatabaseException):
        raise
    except Exception as e:
        logger.error(f"Failed to book appointment: {e}")
        raise DatabaseException(message="Failed to book appointment.")
