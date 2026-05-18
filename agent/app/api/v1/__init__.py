"""API v1 module."""

from fastapi import APIRouter
from app.api.v1.routes import generation_router, chat_router

api_router = APIRouter()
api_router.include_router(generation_router, tags=["generation"])
api_router.include_router(chat_router, tags=["chat"])

__all__ = ["api_router"]
