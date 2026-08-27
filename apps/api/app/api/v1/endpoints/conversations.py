"""
Conversation Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import uuid

from app.db.session import get_db
from app.schemas.conversation import ConversationCreate, ConversationResponse, MessageCreate, MessageResponse, ConversationUpdate, MessageFeedbackCreate
from app.models.conversation import Conversation, Message, MessageSender, MessageFeedback, ConversationState, ConversationPriority
from app.models.customer import Customer
from app.models.channel import Channel
from app.core.dependencies import get_current_user
from app.core.websocket import manager
from app.models.user import User

router = APIRouter()


def _to_conversation_response(db: Session, c: Conversation) -> ConversationResponse:
    customer = db.query(Customer).filter(Customer.id == c.customer_id).first()
    channel = db.query(Channel).filter(Channel.id == c.channel_id).first() if c.channel_id else None

    return ConversationResponse(
        id=str(c.id),
        organization_id=str(c.organization_id),
        customer_id=str(c.customer_id),
        customer_name=customer.name if customer else None,
        customer_email=customer.email if customer else None,
        channel_id=str(c.channel_id) if c.channel_id else None,
        channel_type=channel.channel_type.value if channel else None,
        ai_agent_id=str(c.ai_agent_id) if c.ai_agent_id else None,
        assigned_to=str(c.assigned_to) if c.assigned_to else None,
        state=c.state.value,
        priority=c.priority.value,
        language=c.language,
        created_at=c.created_at,
        last_message_at=c.last_message_at
    )


def _to_message_response(m: Message) -> MessageResponse:
    return MessageResponse(
        id=str(m.id),
        conversation_id=str(m.conversation_id),
        sender_type=m.sender_type.value,
        sender_id=str(m.sender_id) if m.sender_id else None,
        content=m.content,
        is_internal=m.is_internal,
        metadata=m.extra_metadata,
        created_at=m.created_at
    )


@router.get("/", response_model=List[ConversationResponse])
def list_conversations(
    organization_id: str,
    skip: int = 0,
    limit: int = 100,
    state: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Conversation).filter(
        Conversation.organization_id == uuid.UUID(organization_id)
    )

    if state:
        query = query.filter(Conversation.state == ConversationState(state))

    conversations = query.order_by(Conversation.last_message_at.desc()).offset(skip).limit(limit).all()

    return [_to_conversation_response(db, c) for c in conversations]


@router.post("/", response_model=ConversationResponse)
def create_conversation(
    organization_id: str,
    conversation_data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = Conversation(
        organization_id=uuid.UUID(organization_id),
        customer_id=uuid.UUID(conversation_data.customer_id),
        channel_id=uuid.UUID(conversation_data.channel_id) if conversation_data.channel_id else None,
        ai_agent_id=uuid.UUID(conversation_data.ai_agent_id) if conversation_data.ai_agent_id else None,
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return _to_conversation_response(db, conversation)


@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation(
    organization_id: str,
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == uuid.UUID(conversation_id),
        Conversation.organization_id == uuid.UUID(organization_id)
    ).first()

    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    return _to_conversation_response(db, conversation)


@router.patch("/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    organization_id: str,
    conversation_id: str,
    update_data: ConversationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == uuid.UUID(conversation_id),
        Conversation.organization_id == uuid.UUID(organization_id)
    ).first()

    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    if update_data.state:
        conversation.state = ConversationState(update_data.state)
    if update_data.priority:
        conversation.priority = ConversationPriority(update_data.priority)
    if update_data.assigned_to:
        conversation.assigned_to = uuid.UUID(update_data.assigned_to)

    db.commit()
    db.refresh(conversation)

    await manager.broadcast_message_event(
        "conversation.updated",
        organization_id,
        conversation_id,
        {
            "state": conversation.state.value,
            "priority": conversation.priority.value,
            "assigned_to": str(conversation.assigned_to) if conversation.assigned_to else None,
        },
    )

    return _to_conversation_response(db, conversation)


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
def list_messages(
    organization_id: str,
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    messages = db.query(Message).filter(
        Message.conversation_id == uuid.UUID(conversation_id)
    ).order_by(Message.created_at.asc()).all()

    return [_to_message_response(m) for m in messages]


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
async def create_message(
    organization_id: str,
    conversation_id: str,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    message = Message(
        conversation_id=uuid.UUID(conversation_id),
        sender_type=MessageSender.HUMAN,
        sender_id=current_user.id,
        content=message_data.content,
        is_internal=message_data.is_internal or False,
    )
    db.add(message)

    conversation = db.query(Conversation).filter(Conversation.id == uuid.UUID(conversation_id)).first()
    if conversation:
        conversation.last_message_at = datetime.utcnow()

    db.commit()
    db.refresh(message)

    response = _to_message_response(message)

    if not message.is_internal:
        await manager.broadcast_message_event(
            "message.created",
            organization_id,
            conversation_id,
            {"message": response.model_dump(mode="json")},
        )

    return response


@router.post("/messages/{message_id}/feedback")
def add_message_feedback(
    organization_id: str,
    message_id: str,
    feedback_data: MessageFeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    feedback = MessageFeedback(
        message_id=uuid.UUID(message_id),
        is_helpful=feedback_data.is_helpful,
        rating=feedback_data.rating,
        comment=feedback_data.comment,
    )
    db.add(feedback)
    db.commit()

    return {"message": "Feedback recorded"}
