"""
GJ 5 Fashion — Global Error Handler
=====================================
Catches all unhandled exceptions and returns consistent error responses.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.logger import logger
from app.utils.exceptions import GJ5Exception
from app.utils.response_formatter import error_response
from app.constants import Messages


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global exception handlers to the FastAPI app."""

    @app.exception_handler(GJ5Exception)
    async def gj5_exception_handler(request: Request, exc: GJ5Exception):
        """Handle domain-specific exceptions."""
        logger.error(f"GJ5Exception: {exc.message} | Path: {request.url.path}")
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(message=exc.message, data=exc.data),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        """Handle Pydantic validation errors with a clean response."""
        logger.warning(f"Validation error: {exc.errors()} | Path: {request.url.path}")

        # Extract readable error details
        errors = [
            {
                "field": " → ".join(str(loc) for loc in err["loc"]),
                "message": err["msg"],
                "type": err["type"],
            }
            for err in exc.errors()
        ]

        return JSONResponse(
            status_code=422,
            content=error_response(
                message=Messages.VALIDATION_ERROR,
                data=errors,
            ),
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Catch-all for unexpected errors."""
        logger.exception(f"Unhandled exception: {exc} | Path: {request.url.path}")
        return JSONResponse(
            status_code=500,
            content=error_response(message=Messages.INTERNAL_ERROR),
        )
