"""
Public Widget Endpoints

Unauthenticated by design — these back the embeddable website chat widget
(see /widget.js). Access is scoped by the public ai_agent_id in the path,
never by an internal auth token. CORS for this router is opened to any
origin in main.py so the widget can be embedded on third-party sites.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uuid

from app.db.session import get_db
from app.models.ai_agent import AIAgent
from app.models.organization import Organization
from app.models.customer import Customer
from app.models.channel import Channel, ChannelType
from app.models.conversation import Conversation, ConversationState, Message, MessageSender
from app.models.handoff import HumanHandoff, HandoffStatus
from app.services.ai_agent_service import AIAgentService
from app.core.websocket import manager

router = APIRouter()

OPEN_STATES = [
    ConversationState.NEW,
    ConversationState.AI_HANDLING,
    ConversationState.WAITING_CUSTOMER,
    ConversationState.WAITING_AGENT,
    ConversationState.HUMAN_HANDLING,
]


class WidgetConfigResponse(BaseModel):
    agent_id: str
    agent_name: str
    organization_id: str
    organization_name: str
    greeting: str


class WidgetSessionCreate(BaseModel):
    visitor_id: str
    name: Optional[str] = None
    email: Optional[str] = None


class WidgetSessionResponse(BaseModel):
    conversation_id: str
    customer_id: str


class WidgetMessageCreate(BaseModel):
    content: str


class WidgetMessageResponse(BaseModel):
    id: str
    sender_type: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


def _get_active_agent(db: Session, agent_id: str) -> AIAgent:
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    agent = db.query(AIAgent).filter(AIAgent.id == agent_uuid, AIAgent.is_active == True).first()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    return agent


def _to_message_response(message: Message) -> WidgetMessageResponse:
    return WidgetMessageResponse(
        id=str(message.id),
        sender_type=message.sender_type.value,
        content=message.content,
        created_at=message.created_at,
    )


@router.get("/{agent_id}/config", response_model=WidgetConfigResponse)
def get_widget_config(agent_id: str, db: Session = Depends(get_db)):
    agent = _get_active_agent(db, agent_id)
    organization = db.query(Organization).filter(Organization.id == agent.organization_id).first()

    return WidgetConfigResponse(
        agent_id=str(agent.id),
        agent_name=agent.name,
        organization_id=str(agent.organization_id),
        organization_name=organization.name if organization else "",
        greeting=agent.fallback_message or f"Hi! I'm {agent.name}. How can I help you today?",
    )


@router.post("/{agent_id}/session", response_model=WidgetSessionResponse)
def create_widget_session(agent_id: str, session_data: WidgetSessionCreate, db: Session = Depends(get_db)):
    agent = _get_active_agent(db, agent_id)

    customer = db.query(Customer).filter(
        Customer.organization_id == agent.organization_id,
        Customer.external_id == session_data.visitor_id,
    ).first()
    if not customer:
        customer = Customer(
            organization_id=agent.organization_id,
            external_id=session_data.visitor_id,
            name=session_data.name,
            email=session_data.email,
            language="en",
        )
        db.add(customer)
        db.flush()

    channel = db.query(Channel).filter(
        Channel.organization_id == agent.organization_id,
        Channel.channel_type == ChannelType.WEBSITE,
    ).first()
    if not channel:
        channel = Channel(
            organization_id=agent.organization_id,
            name="Website Widget",
            channel_type=ChannelType.WEBSITE,
        )
        db.add(channel)
        db.flush()

    conversation = db.query(Conversation).filter(
        Conversation.organization_id == agent.organization_id,
        Conversation.customer_id == customer.id,
        Conversation.channel_id == channel.id,
        Conversation.state.in_(OPEN_STATES),
    ).order_by(Conversation.created_at.desc()).first()

    if not conversation:
        conversation = Conversation(
            organization_id=agent.organization_id,
            customer_id=customer.id,
            channel_id=channel.id,
            ai_agent_id=agent.id,
            state=ConversationState.NEW,
        )
        db.add(conversation)
        db.flush()

    db.commit()

    return WidgetSessionResponse(
        conversation_id=str(conversation.id),
        customer_id=str(customer.id),
    )


@router.get("/{agent_id}/conversations/{conversation_id}/messages", response_model=List[WidgetMessageResponse])
def list_widget_messages(agent_id: str, conversation_id: str, db: Session = Depends(get_db)):
    agent = _get_active_agent(db, agent_id)
    messages = db.query(Message).join(Conversation).filter(
        Message.conversation_id == uuid.UUID(conversation_id),
        Conversation.organization_id == agent.organization_id,
        Message.is_internal == False,
    ).order_by(Message.created_at.asc()).all()

    return [_to_message_response(m) for m in messages]


@router.post("/{agent_id}/conversations/{conversation_id}/messages", response_model=List[WidgetMessageResponse])
async def send_widget_message(
    agent_id: str,
    conversation_id: str,
    message_data: WidgetMessageCreate,
    db: Session = Depends(get_db),
):
    agent = _get_active_agent(db, agent_id)
    conversation = db.query(Conversation).filter(
        Conversation.id == uuid.UUID(conversation_id),
        Conversation.organization_id == agent.organization_id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    history_rows = db.query(Message).filter(
        Message.conversation_id == conversation.id,
        Message.is_internal == False,
    ).order_by(Message.created_at.asc()).all()

    history = [
        {"role": "user" if m.sender_type == MessageSender.CUSTOMER else "assistant", "content": m.content}
        for m in history_rows
    ]

    customer_message = Message(
        conversation_id=conversation.id,
        sender_type=MessageSender.CUSTOMER,
        content=message_data.content,
    )
    db.add(customer_message)
    conversation.last_message_at = datetime.utcnow()
    db.commit()
    db.refresh(customer_message)

    await manager.broadcast_message_event(
        "message.created",
        str(agent.organization_id),
        str(conversation.id),
        {"message": _to_message_response(customer_message).model_dump(mode="json")},
    )

    result = AIAgentService(db, agent).process_message(
        message=message_data.content,
        conversation_id=conversation.id,
        customer_id=conversation.customer_id,
        conversation_history=history,
    )

    ai_message = Message(
        conversation_id=conversation.id,
        sender_type=MessageSender.AI,
        content=result["response"],
        model=result.get("model"),
        provider=result.get("provider"),
        confidence=result.get("confidence"),
        retrieval_chunks=result.get("retrieval_chunks"),
    )
    db.add(ai_message)

    if result.get("should_escalate"):
        conversation.state = ConversationState.WAITING_AGENT
        db.add(HumanHandoff(
            conversation_id=conversation.id,
            organization_id=agent.organization_id,
            reason="Low AI confidence" if not result.get("error") else "AI provider error",
            status=HandoffStatus.PENDING,
        ))
    else:
        conversation.state = ConversationState.AI_HANDLING

    conversation.last_message_at = datetime.utcnow()
    db.commit()
    db.refresh(ai_message)

    await manager.broadcast_message_event(
        "message.created",
        str(agent.organization_id),
        str(conversation.id),
        {"message": _to_message_response(ai_message).model_dump(mode="json")},
    )

    return [_to_message_response(customer_message), _to_message_response(ai_message)]
