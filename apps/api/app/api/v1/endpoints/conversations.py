"""
Conversation Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.db.session import get_db
from app.schemas.conversation import ConversationCreate, ConversationResponse, MessageCreate, MessageResponse, ConversationUpdate, MessageFeedbackCreate
from app.models.conversation import Conversation, Message, MessageSender, MessageFeedback
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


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
        from app.models.conversation import ConversationState
        query = query.filter(Conversation.state == ConversationState(state))
    
    conversations = query.order_by(Conversation.last_message_at.desc()).offset(skip).limit(limit).all()
    
    return [ConversationResponse(
        id=str(c.id),
        organization_id=str(c.organization_id),
        customer_id=str(c.customer_id),
        channel_id=str(c.channel_id) if c.channel_id else None,
        ai_agent_id=str(c.ai_agent_id) if c.ai_agent_id else None,
        assigned_to=str(c.assigned_to) if c.assigned_to else None,
        state=c.state.value,
        priority=c.priority.value,
        language=c.language,
        created_at=c.created_at,
        last_message_at=c.last_message_at
    ) for c in conversations]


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
    
    return ConversationResponse(
        id=str(conversation.id),
        organization_id=str(conversation.organization_id),
        customer_id=str(conversation.customer_id),
        channel_id=str(conversation.channel_id) if conversation.channel_id else None,
        ai_agent_id=str(conversation.ai_agent_id) if conversation.ai_agent_id else None,
        assigned_to=str(conversation.assigned_to) if conversation.assigned_to else None,
        state=conversation.state.value,
        priority=conversation.priority.value,
        language=conversation.language,
        created_at=conversation.created_at,
        last_message_at=conversation.last_message_at
    )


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
    
    return ConversationResponse(
        id=str(conversation.id),
        organization_id=str(conversation.organization_id),
        customer_id=str(conversation.customer_id),
        channel_id=str(conversation.channel_id) if conversation.channel_id else None,
        ai_agent_id=str(conversation.ai_agent_id) if conversation.ai_agent_id else None,
        assigned_to=str(conversation.assigned_to) if conversation.assigned_to else None,
        state=conversation.state.value,
        priority=conversation.priority.value,
        language=conversation.language,
        created_at=conversation.created_at,
        last_message_at=conversation.last_message_at
    )


@router.patch("/{conversation_id}", response_model=ConversationResponse)
def update_conversation(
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
        from app.models.conversation import ConversationState
        conversation.state = ConversationState(update_data.state)
    if update_data.priority:
        from app.models.conversation import ConversationPriority
        conversation.priority = ConversationPriority(update_data.priority)
    if update_data.assigned_to:
        conversation.assigned_to = uuid.UUID(update_data.assigned_to)
    
    db.commit()
    db.refresh(conversation)
    
    return ConversationResponse(
        id=str(conversation.id),
        organization_id=str(conversation.organization_id),
        customer_id=str(conversation.customer_id),
        channel_id=str(conversation.channel_id) if conversation.channel_id else None,
        ai_agent_id=str(conversation.ai_agent_id) if conversation.ai_agent_id else None,
        assigned_to=str(conversation.assigned_to) if conversation.assigned_to else None,
        state=conversation.state.value,
        priority=conversation.priority.value,
        language=conversation.language,
        created_at=conversation.created_at,
        last_message_at=conversation.last_message_at
    )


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
    
    return [MessageResponse(
        id=str(m.id),
        conversation_id=str(m.conversation_id),
        sender_type=m.sender_type.value,
        sender_id=str(m.sender_id) if m.sender_id else None,
        content=m.content,
        is_internal=m.is_internal,
        metadata=m.metadata,
        created_at=m.created_at
    ) for m in messages]


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
def create_message(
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
    
    from datetime import datetime
    conversation = db.query(Conversation).filter(Conversation.id == uuid.UUID(conversation_id)).first()
    if conversation:
        conversation.last_message_at = datetime.utcnow()
    
    db.commit()
    db.refresh(message)
    
    return MessageResponse(
        id=str(message.id),
        conversation_id=str(message.conversation_id),
        sender_type=message.sender_type.value,
        sender_id=str(message.sender_id) if message.sender_id else None,
        content=message.content,
        is_internal=message.is_internal,
        metadata=message.metadata,
        created_at=message.created_at
    )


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
