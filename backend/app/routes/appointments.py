"""
GJ 5 Fashion — Appointment Routes
====================================
REST endpoints for booking store visit appointments.
"""

from fastapi import APIRouter

from app.services import appointment_service
from app.schemas.request import BookAppointmentRequest
from app.schemas.response import APIResponse
from app.utils.response_formatter import success_response
from app.constants import Messages

router = APIRouter()


@router.post(
    "/book-appointment",
    response_model=APIResponse,
    status_code=201,
    summary="Book a store visit appointment",
    description="Books an appointment for a customer to visit a specific branch.",
)
async def book_appointment(appointment: BookAppointmentRequest):
    """Book a new appointment."""
    booked = await appointment_service.book_appointment(appointment)
    return success_response(
        message=Messages.APPOINTMENT_BOOKED,
        data={
            "customer_name": booked["customer_name"],
            "phone": booked["phone"],
            "branch_city": booked["branch_city"],
            "appointment_date": booked["appointment_date"],
            "appointment_time": booked["appointment_time"],
            "status": booked["status"],
        },
    )
