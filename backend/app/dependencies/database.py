"""
GJ 5 Fashion — Database Dependency
====================================
FastAPI dependency injection for Supabase client access.
"""

from supabase import Client
from app.db.supabase_client import supabase


def get_supabase() -> Client:
    """
    Dependency that provides the Supabase client to route handlers.

    Usage in routes:
        @router.get("/example")
        async def example(db: Client = Depends(get_supabase)):
            ...
    """
    return supabase
