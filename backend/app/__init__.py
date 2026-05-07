"""
GJ 5 Fashion — Application Factory
====================================
Uses the factory pattern so the app can be created with different
configurations (dev / test / prod) without circular imports.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logger import logger
from app.middleware.request_logger import RequestLoggerMiddleware
from app.middleware.error_handler import register_exception_handlers
from app.routes import branches, collections, inventory, leads, appointments, retell, calls


def create_app() -> FastAPI:
    """Build and return a fully configured FastAPI instance."""

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Voice AI Receptionist backend for GJ 5 Fashion — "
            "a premium wedding clothing business. Exposes REST APIs "
            "consumed by AI voice agents and internal dashboards."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # ── CORS ────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Custom Middleware ───────────────────────────────────────────
    app.add_middleware(RequestLoggerMiddleware)

    # ── Exception Handlers ─────────────────────────────────────────
    register_exception_handlers(app)

    # ── Routers ────────────────────────────────────────────────────
    api_prefix = "/api/v1"
    app.include_router(branches.router, prefix=api_prefix, tags=["Branches"])
    app.include_router(collections.router, prefix=api_prefix, tags=["Collections"])
    app.include_router(inventory.router, prefix=api_prefix, tags=["Inventory"])
    app.include_router(leads.router, prefix=api_prefix, tags=["Leads"])
    app.include_router(appointments.router, prefix=api_prefix, tags=["Appointments"])
    app.include_router(retell.router, prefix=f"{api_prefix}/retell", tags=["Retell AI"])
    app.include_router(calls.router, prefix=api_prefix, tags=["Call Management"])

    # ── Health Check ───────────────────────────────────────────────
    @app.get("/health", tags=["System"])
    async def health_check():
        return {"status": "healthy", "service": settings.APP_NAME}

    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} initialized")

    return app
