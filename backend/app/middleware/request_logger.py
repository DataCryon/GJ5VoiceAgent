"""
GJ 5 Fashion — Request Logger Middleware
==========================================
Logs every incoming request with method, path, status, and duration.
"""

import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.logger import logger


class RequestLoggerMiddleware(BaseHTTPMiddleware):
    """Middleware that logs request details and response timing."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.time()

        # Log incoming request
        logger.info(
            f"➡️  {request.method} {request.url.path} "
            f"| Client: {request.client.host if request.client else 'unknown'}"
        )

        # Process request
        response: Response = await call_next(request)

        # Calculate duration
        duration_ms = round((time.time() - start_time) * 1000, 2)

        # Log response
        logger.info(
            f"⬅️  {request.method} {request.url.path} "
            f"| Status: {response.status_code} "
            f"| Duration: {duration_ms}ms"
        )

        # Add custom header for debugging
        response.headers["X-Process-Time-Ms"] = str(duration_ms)

        return response
