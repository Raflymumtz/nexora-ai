"""
Analytics Endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any
from datetime import datetime, timedelta
import uuid

from app.db.session import get_db
from app.models.conversation import Conversation, Message, MessageFeedback, ConversationState
from app.models.customer import Customer
from app.models.business import Ticket, TicketStatus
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
