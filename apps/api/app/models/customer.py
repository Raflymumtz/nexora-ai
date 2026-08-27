"""
Customer Models
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from app.db.base import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=True)
    email = Column(String, nullable=True, index=True)
    phone = Column(String, nullable=True)
    whatsapp_number = Column(String, nullable=True)
    telegram_id = Column(String, nullable=True)
    external_id = Column(String, nullable=True, index=True)
    company = Column(String, nullable=True)
    language = Column(String, default="en")
    notes = Column(Text, nullable=True)
    extra_metadata = Column("metadata", JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_interaction_at = Column(DateTime(timezone=True), nullable=True)


class CustomerIdentifier(Base):
    __tablename__ = "customer_identifiers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    identifier_type = Column(String, nullable=False)
    identifier_value = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
