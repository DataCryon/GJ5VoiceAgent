"""Schemas package — API request/response contracts."""

from app.schemas.request import SaveLeadRequest, BookAppointmentRequest
from app.schemas.response import (
    APIResponse,
    BranchResponse,
    BranchTimingResponse,
    CollectionPriceResponse,
    SizeAvailabilityResponse,
    LeadSavedResponse,
    AppointmentBookedResponse,
)
from app.schemas.retell import (
    RetellWebhookPayload,
    RetellFunctionCallPayload,
    RetellFunctionCallResponse,
    RetellWebhookResponse,
    RetellToolDefinition,
)
from app.schemas.calls import (
    CreatePhoneCallRequest,
    CreatePhoneCallResponse,
    CreateWebCallRequest,
    CreateWebCallResponse,
    CallDetailResponse,
    CallListResponse,
)

__all__ = [
    "SaveLeadRequest",
    "BookAppointmentRequest",
    "APIResponse",
    "BranchResponse",
    "BranchTimingResponse",
    "CollectionPriceResponse",
    "SizeAvailabilityResponse",
    "LeadSavedResponse",
    "AppointmentBookedResponse",
    "RetellWebhookPayload",
    "RetellFunctionCallPayload",
    "RetellFunctionCallResponse",
    "RetellWebhookResponse",
    "RetellToolDefinition",
    "CreatePhoneCallRequest",
    "CreatePhoneCallResponse",
    "CreateWebCallRequest",
    "CreateWebCallResponse",
    "CallDetailResponse",
    "CallListResponse",
]
