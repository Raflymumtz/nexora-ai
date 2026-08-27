"""
Channel Endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid

from app.db.session import get_db
from app.models.channel import Channel, ChannelType
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


class ChannelResponse(BaseModel):
    id: str
    organization_id: str
    name: str
    channel_type: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/", response_model=List[ChannelResponse])
def list_channels(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    channels = db.query(Channel).filter(
        Channel.organization_id == uuid.UUID(organization_id)
    ).all()
    
    return [ChannelResponse(
        id=str(c.id),
        organization_id=str(c.organization_id),
        name=c.name,
        channel_type=c.channel_type.value,
        is_active=c.is_active,
        created_at=c.created_at
    ) for c in channels]
