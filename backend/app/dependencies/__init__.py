"""Dependencies package — DI providers for routes."""

from app.dependencies.database import get_supabase
from app.dependencies.auth import require_auth
from app.dependencies.validators import validate_city, validate_category

__all__ = ["get_supabase", "require_auth", "validate_city", "validate_category"]
