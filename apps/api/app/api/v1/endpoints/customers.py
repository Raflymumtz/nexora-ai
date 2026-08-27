"""
Customer Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid

from app.db.session import get_db
from app.models.customer import Customer
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


class CustomerCreate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    whatsapp_number: Optional[str] = None
    telegram_id: Optional[str] = None
    external_id: Optional[str] = None
    company: Optional[str] = None
    language: str = "en"
    notes: Optional[str] = None


class CustomerResponse(BaseModel):
    id: str
    organization_id: str
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    whatsapp_number: Optional[str]
    telegram_id: Optional[str]
    external_id: Optional[str]
    company: Optional[str]
    language: str
    notes: Optional[str]
    created_at: datetime
    last_interaction_at: Optional[datetime]

    class Config:
        from_attributes = True


@router.get("/", response_model=List[CustomerResponse])
def list_customers(
    organization_id: str,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    customers = db.query(Customer).filter(
        Customer.organization_id == uuid.UUID(organization_id)
    ).offset(skip).limit(limit).all()
    
    return [CustomerResponse(
        id=str(c.id),
        organization_id=str(c.organization_id),
        name=c.name,
        email=c.email,
        phone=c.phone,
        whatsapp_number=c.whatsapp_number,
        telegram_id=c.telegram_id,
        external_id=c.external_id,
        company=c.company,
        language=c.language,
        notes=c.notes,
        created_at=c.created_at,
        last_interaction_at=c.last_interaction_at
    ) for c in customers]


@router.post("/", response_model=CustomerResponse)
def create_customer(
    organization_id: str,
    customer_data: CustomerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    customer = Customer(
        organization_id=uuid.UUID(organization_id),
        **customer_data.dict()
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    
    return CustomerResponse(
        id=str(customer.id),
        organization_id=str(customer.organization_id),
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        whatsapp_number=customer.whatsapp_number,
        telegram_id=customer.telegram_id,
        external_id=customer.external_id,
        company=customer.company,
        language=customer.language,
        notes=customer.notes,
        created_at=customer.created_at,
        last_interaction_at=customer.last_interaction_at
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    organization_id: str,
    customer_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == uuid.UUID(customer_id),
        Customer.organization_id == uuid.UUID(organization_id)
    ).first()
    
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    return CustomerResponse(
        id=str(customer.id),
        organization_id=str(customer.organization_id),
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        whatsapp_number=customer.whatsapp_number,
        telegram_id=customer.telegram_id,
        external_id=customer.external_id,
        company=customer.company,
        language=customer.language,
        notes=customer.notes,
        created_at=customer.created_at,
        last_interaction_at=customer.last_interaction_at
    )
