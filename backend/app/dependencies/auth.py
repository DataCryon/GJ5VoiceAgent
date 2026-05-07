"""
GJ 5 Fashion — Auth Dependencies (Placeholder)
=================================================
Placeholder authentication dependencies.
Wire up JWT / OAuth / API key validation here when ready.
"""

from fastapi import Depends
from app.core.security import verify_api_key


async def require_auth(api_key: str = Depends(verify_api_key)) -> str:
    """
    Dependency that enforces authentication.
    Currently validates API key from X-API-Key header.

    Usage:
        @router.post("/protected", dependencies=[Depends(require_auth)])
        async def protected_route():
            ...
    """
    return api_key
