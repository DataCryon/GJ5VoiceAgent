"""
GJ 5 Fashion — Voice AI Receptionist Backend
=============================================
Production entry point for the FastAPI application.
Initializes the app, registers routes, and starts the server.
"""

import uvicorn
from app import create_app
from app.core.config import settings

# Create the FastAPI application instance
app = create_app()


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
