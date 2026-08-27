"""
AI Agent Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid

from app.db.session import get_db
from app.models.ai_agent import AIAgent, AIMode
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


class AIAgentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    system_prompt: str
    model_provider: str = "openai"
    model: str = "gpt-4"
    temperature: float = 0.7
    language: str = "en"
    fallback_message: Optional[str] = None
    confidence_threshold: float = 0.7
    mode: str = "AUTOPILOT"


class AIAgentResponse(BaseModel):
    id: str
    organization_id: str
    name: str
    description: Optional[str]
    system_prompt: str
    model_provider: str
    model: str
    temperature: float
    language: str
    fallback_message: Optional[str]
    confidence_threshold: float
    mode: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/", response_model=List[AIAgentResponse])
def list_ai_agents(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    agents = db.query(AIAgent).filter(
        AIAgent.organization_id == uuid.UUID(organization_id)
    ).all()
    
    return [AIAgentResponse(
        id=str(a.id),
        organization_id=str(a.organization_id),
        name=a.name,
        description=a.description,
        system_prompt=a.system_prompt,
        model_provider=a.model_provider,
        model=a.model,
        temperature=a.temperature,
        language=a.language,
        fallback_message=a.fallback_message,
        confidence_threshold=a.confidence_threshold,
        mode=a.mode.value,
        is_active=a.is_active,
        created_at=a.created_at
    ) for a in agents]


@router.post("/", response_model=AIAgentResponse)
def create_ai_agent(
    organization_id: str,
    agent_data: AIAgentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    agent = AIAgent(
        organization_id=uuid.UUID(organization_id),
        name=agent_data.name,
        description=agent_data.description,
        system_prompt=agent_data.system_prompt,
        model_provider=agent_data.model_provider,
        model=agent_data.model,
        temperature=agent_data.temperature,
        language=agent_data.language,
        fallback_message=agent_data.fallback_message,
        confidence_threshold=agent_data.confidence_threshold,
        mode=AIMode(agent_data.mode),
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    
    return AIAgentResponse(
        id=str(agent.id),
        organization_id=str(agent.organization_id),
        name=agent.name,
        description=agent.description,
        system_prompt=agent.system_prompt,
        model_provider=agent.model_provider,
        model=agent.model,
        temperature=agent.temperature,
        language=agent.language,
        fallback_message=agent.fallback_message,
        confidence_threshold=agent.confidence_threshold,
        mode=agent.mode.value,
        is_active=agent.is_active,
        created_at=agent.created_at
    )


@router.get("/{agent_id}", response_model=AIAgentResponse)
def get_ai_agent(
    organization_id: str,
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    agent = db.query(AIAgent).filter(
        AIAgent.id == uuid.UUID(agent_id),
        AIAgent.organization_id == uuid.UUID(organization_id)
    ).first()
    
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI Agent not found")
    
    return AIAgentResponse(
        id=str(agent.id),
        organization_id=str(agent.organization_id),
        name=agent.name,
        description=agent.description,
        system_prompt=agent.system_prompt,
        model_provider=agent.model_provider,
        model=agent.model,
        temperature=agent.temperature,
        language=agent.language,
        fallback_message=agent.fallback_message,
        confidence_threshold=agent.confidence_threshold,
        mode=agent.mode.value,
        is_active=agent.is_active,
        created_at=agent.created_at
    )
