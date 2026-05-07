"""
GJ 5 Fashion — Security Utilities
===================================
Placeholder module for authentication, API key validation,
and future JWT/OAuth integration.
"""

from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

# ── API Key Header (for future use) ───────────────────────────────
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """
    Validate the incoming API key.
    Currently a placeholder — returns the key as-is.
    Wire this into routes once authentication is enabled.
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key in X-API-Key header.",
        )
    # TODO: Validate against stored keys in Supabase
    return api_key
