"""
AI Agent Models
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Float, Enum as SQLEnum, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from app.db.base import Base


class AIMode(str, enum.Enum):
    AUTOPILOT = "AUTOPILOT"
    COPILOT = "COPILOT"
    HUMAN_ONLY = "HUMAN_ONLY"


class AIAgent(Base):
    __tablename__ = "ai_agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    system_prompt = Column(Text, nullable=False)
    model_provider = Column(String, default="openai")
    model = Column(String, default="gpt-4")
    temperature = Column(Float, default=0.7)
    language = Column(String, default="en")
    fallback_message = Column(Text, nullable=True)
    confidence_threshold = Column(Float, default=0.7)
    mode = Column(SQLEnum(AIMode), default=AIMode.AUTOPILOT)
    is_active = Column(Boolean, default=True)
    extra_metadata = Column("metadata", JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class AIAgentConfig(Base):
    __tablename__ = "ai_agent_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id", ondelete="CASCADE"), nullable=False)
    knowledge_base_ids = Column(JSON, nullable=True)
    enabled_tools = Column(JSON, nullable=True)
    escalation_rules = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
