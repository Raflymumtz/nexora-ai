"""
Analytics Endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Dict, Any, List
from datetime import datetime, timedelta
import uuid

from app.db.session import get_db
from app.models.conversation import Conversation, Message, MessageFeedback, ConversationState
from app.models.customer import Customer
from app.models.business import Ticket, TicketStatus
from app.models.channel import Channel
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/overview")
def get_analytics_overview(
    organization_id: str,
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    start_date = datetime.utcnow() - timedelta(days=days)
    org_id = uuid.UUID(organization_id)
    
    total_conversations = db.query(func.count(Conversation.id)).filter(
        Conversation.organization_id == org_id,
        Conversation.created_at >= start_date
    ).scalar()
    
    ai_resolved = db.query(func.count(Conversation.id)).filter(
        Conversation.organization_id == org_id,
        Conversation.state == ConversationState.RESOLVED,
        Conversation.assigned_to.is_(None),
        Conversation.created_at >= start_date
    ).scalar()
    
    human_escalated = db.query(func.count(Conversation.id)).filter(
        Conversation.organization_id == org_id,
        Conversation.assigned_to.isnot(None),
        Conversation.created_at >= start_date
    ).scalar()
    
    total_customers = db.query(func.count(Customer.id)).filter(
        Customer.organization_id == org_id
    ).scalar()
    
    open_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.organization_id == org_id,
        Ticket.status.in_([TicketStatus.OPEN, TicketStatus.IN_PROGRESS])
    ).scalar()
    
    resolved_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.organization_id == org_id,
        Ticket.status == TicketStatus.RESOLVED,
        Ticket.resolved_at >= start_date
    ).scalar()
    
    feedback_count = db.query(func.count(MessageFeedback.id)).filter(
        MessageFeedback.is_helpful == True
    ).scalar()
    
    total_feedback = db.query(func.count(MessageFeedback.id)).scalar()
    
    csat = 0
    if total_feedback and total_feedback > 0:
        csat = (feedback_count / total_feedback) * 100
    
    ai_resolution_rate = 0
    if total_conversations and total_conversations > 0:
        ai_resolution_rate = (ai_resolved / total_conversations) * 100
    
    return {
        "total_conversations": total_conversations or 0,
        "ai_resolved": ai_resolved or 0,
        "human_escalated": human_escalated or 0,
        "ai_resolution_rate": round(ai_resolution_rate, 2),
        "total_customers": total_customers or 0,
        "open_tickets": open_tickets or 0,
        "resolved_tickets": resolved_tickets or 0,
        "csat": round(csat, 2),
        "period_days": days
    }


@router.get("/timeseries")
def get_analytics_timeseries(
    organization_id: str,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Daily conversation volume, split into AI-resolved vs human-escalated, for charting."""
    start_date = datetime.utcnow() - timedelta(days=days)
    org_id = uuid.UUID(organization_id)

    day = func.date(Conversation.created_at)

    rows = db.query(
        day.label("day"),
        func.count(Conversation.id).label("total"),
        func.sum(case((Conversation.assigned_to.isnot(None), 1), else_=0)).label("escalated"),
    ).filter(
        Conversation.organization_id == org_id,
        Conversation.created_at >= start_date,
    ).group_by(day).order_by(day).all()

    series = [
        {
            "date": str(r.day),
            "conversations": int(r.total or 0),
            "escalated": int(r.escalated or 0),
            "ai_resolved": int((r.total or 0) - (r.escalated or 0)),
        }
        for r in rows
    ]

    return {"series": series, "period_days": days}


@router.get("/channels")
def get_analytics_channels(
    organization_id: str,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Conversation volume grouped by channel type, for the channel-mix chart."""
    start_date = datetime.utcnow() - timedelta(days=days)
    org_id = uuid.UUID(organization_id)

    rows = db.query(
        Channel.channel_type,
        func.count(Conversation.id).label("total"),
    ).join(
        Conversation, Conversation.channel_id == Channel.id
    ).filter(
        Conversation.organization_id == org_id,
        Conversation.created_at >= start_date,
    ).group_by(Channel.channel_type).all()

    return {
        "channels": [
            {"channel": r.channel_type.value, "conversations": int(r.total or 0)}
            for r in rows
        ]
    }
