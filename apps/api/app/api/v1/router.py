"""
API V1 Router
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, organizations, customers, conversations, knowledge, ai_agents, business, channels, analytics, widget, ws

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["Organizations"])
api_router.include_router(customers.router, prefix="/customers", tags=["Customers"])
api_router.include_router(conversations.router, prefix="/conversations", tags=["Conversations"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["Knowledge"])
api_router.include_router(ai_agents.router, prefix="/ai-agents", tags=["AI Agents"])
api_router.include_router(business.router, prefix="/business", tags=["Business"])
api_router.include_router(channels.router, prefix="/channels", tags=["Channels"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(widget.router, prefix="/widget", tags=["Widget"])
api_router.include_router(ws.router, prefix="/ws", tags=["WebSocket"])
