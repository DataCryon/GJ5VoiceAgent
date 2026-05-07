"""
GJ 5 Fashion — Retell AI Signature Verification
==================================================
Verifies that incoming requests actually originate from Retell AI
using the X-Retell-Signature header and your webhook secret.
"""

import hashlib
import hmac
from typing import Optional

from fastapi import Request, HTTPException, status

from app.core.config import settings
from app.core.logger import logger


async def verify_retell_signature(request: Request) -> Optional[bytes]:
    """
    FastAPI dependency that verifies the X-Retell-Signature header.

    If RETELL_WEBHOOK_SECRET is not configured (dev mode), verification
    is skipped with a warning. In production, invalid signatures
    raise a 401 Unauthorized.

    Returns:
        The raw request body bytes (so the route can parse it).
    """
    raw_body = await request.body()

    # If no webhook secret is configured, skip verification (dev mode)
    if not settings.RETELL_WEBHOOK_SECRET:
        logger.warning(
            "⚠️  Retell signature verification SKIPPED — "
            "RETELL_WEBHOOK_SECRET not set in .env"
        )
        return raw_body

    # Get the signature header
    signature = request.headers.get("x-retell-signature", "")

    if not signature:
        logger.error("❌ Missing X-Retell-Signature header")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Retell-Signature header.",
        )

    # Compute expected signature
    expected = hmac.new(
        settings.RETELL_WEBHOOK_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    # Constant-time comparison to prevent timing attacks
    if not hmac.compare_digest(signature, expected):
        logger.error("❌ Invalid Retell signature — request rejected")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Retell signature.",
        )

    logger.debug("✅ Retell signature verified")
    return raw_body
