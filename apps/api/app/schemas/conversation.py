"""
Conversation Schemas
"""
from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class MessageCreate(BaseModel):
    content: str
    is_internal: Optional[bool] = False


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    sender_type: str
    sender_id: Optional[str]
    content: str
    is_internal: bool
    metadata: Optional[dict]
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationCreate(BaseModel):
    customer_id: str
    channel_id: Optional[str] = None
    ai_agent_id: Optional[str] = None


class ConversationResponse(BaseModel):
    id: str
    organization_id: str
    customer_id: str
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    channel_id: Optional[str]
    channel_type: Optional[str] = None
    ai_agent_id: Optional[str]
    assigned_to: Optional[str]
    state: str
    priority: str
    language: str
    created_at: datetime
    last_message_at: Optional[datetime]

    class Config:
        from_attributes = True


class ConversationUpdate(BaseModel):
    state: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None


class MessageFeedbackCreate(BaseModel):
    is_helpful: Optional[bool] = None
    rating: Optional[int] = None
    comment: Optional[str] = None
