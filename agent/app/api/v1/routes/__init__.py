"""API v1 routes."""

from app.api.v1.routes.generation import router as generation_router
from app.api.v1.routes.chat import router as chat_router

__all__ = ["generation_router", "chat_router"]
