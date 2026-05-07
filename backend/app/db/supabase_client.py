"""
GJ 5 Fashion — Supabase Client
================================
Creates a reusable Supabase client singleton.
All database interactions flow through this module.
"""

from supabase import create_client, Client

from app.core.config import settings
from app.core.logger import logger


def _create_supabase_client() -> Client:
    """
    Initialize the Supabase client using env credentials.
    Raises a clear error if credentials are missing.
    """
    if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
        logger.error(
            "❌ SUPABASE_URL and SUPABASE_KEY must be set in .env"
        )
        raise ValueError(
            "Missing Supabase credentials. "
            "Set SUPABASE_URL and SUPABASE_KEY in your .env file."
        )

    client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
    logger.info("✅ Supabase client connected successfully")
    return client


# Singleton Supabase client instance
supabase: Client = _create_supabase_client()
