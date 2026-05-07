"""
GJ 5 Fashion — Application Settings
=====================================
Central configuration using pydantic-settings.
All environment variables are loaded and validated here.
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application-wide settings sourced from environment variables.
    Pydantic automatically reads from `.env` and validates types.
    """

    # ── Application ────────────────────────────────────────────────
    APP_NAME: str = "GJ 5 Fashion Voice AI"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # ── Server ─────────────────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ── Supabase ───────────────────────────────────────────────────
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""

    # ── CORS ───────────────────────────────────────────────────────
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    # ── Logging ────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"

    # ── Retell AI ───────────────────────────────────────────────────
    RETELL_API_KEY: str = ""
    RETELL_WEBHOOK_SECRET: str = ""
    RETELL_FUNCTION_CALL_URL: str = ""
    RETELL_AGENT_ID: str = ""
    RETELL_FROM_NUMBER: str = ""

    # ── Future Integrations (placeholders) ─────────────────────────
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    WHATSAPP_API_TOKEN: str = ""

    # ── Computed Properties ────────────────────────────────────────
    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse comma-separated origins into a list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


# Singleton settings instance used throughout the application
settings = Settings()
