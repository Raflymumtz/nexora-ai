"""
Business Endpoints (Products, Orders, Tickets, Bookings)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid

from app.db.session import get_db
from app.models.business import Product, Order, Ticket, Booking, OrderStatus, TicketStatus, BookingStatus
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


class ProductResponse(BaseModel):
    id: str
    sku: str
    name: str
    description: Optional[str]
    price: float
    stock: int

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: str
    order_number: str
    customer_id: str
    status: str
    subtotal: float
    shipping: float
    total: float
    tracking_number: Optional[str]
    courier: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class TicketResponse(BaseModel):
    id: str
    ticket_number: str
    customer_id: str
    subject: str
    description: str
    category: Optional[str]
    priority: str
    status: str
    assigned_to: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class BookingResponse(BaseModel):
    id: str
    customer_id: str
    service: str
    date: datetime
    start_time: datetime
    end_time: datetime
    status: str
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/products", response_model=List[ProductResponse])
def list_products(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    products = db.query(Product).filter(
        Product.organization_id == uuid.UUID(organization_id)
    ).all()
    
    return [ProductResponse(
        id=str(p.id),
        sku=p.sku,
        name=p.name,
        description=p.description,
        price=p.price,
        stock=p.stock
    ) for p in products]


@router.get("/orders", response_model=List[OrderResponse])
def list_orders(
    organization_id: str,
    customer_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Order).filter(
        Order.organization_id == uuid.UUID(organization_id)
    )
    
    if customer_id:
        query = query.filter(Order.customer_id == uuid.UUID(customer_id))
    
    orders = query.all()
    
    return [OrderResponse(
        id=str(o.id),
        order_number=o.order_number,
        customer_id=str(o.customer_id),
        status=o.status.value,
        subtotal=o.subtotal,
        shipping=o.shipping,
        total=o.total,
        tracking_number=o.tracking_number,
        courier=o.courier,
        created_at=o.created_at
    ) for o in orders]


@router.get("/orders/{order_number}", response_model=OrderResponse)
def get_order(
    organization_id: str,
    order_number: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.order_number == order_number,
        Order.organization_id == uuid.UUID(organization_id)
    ).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    
    return OrderResponse(
        id=str(order.id),
        order_number=order.order_number,
        customer_id=str(order.customer_id),
        status=order.status.value,
        subtotal=order.subtotal,
        shipping=order.shipping,
        total=order.total,
        tracking_number=order.tracking_number,
        courier=order.courier,
        created_at=order.created_at
    )


@router.get("/tickets", response_model=List[TicketResponse])
def list_tickets(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tickets = db.query(Ticket).filter(
        Ticket.organization_id == uuid.UUID(organization_id)
    ).all()
    
    return [TicketResponse(
        id=str(t.id),
        ticket_number=t.ticket_number,
        customer_id=str(t.customer_id),
        subject=t.subject,
        description=t.description,
        category=t.category,
        priority=t.priority.value,
        status=t.status.value,
        assigned_to=str(t.assigned_to) if t.assigned_to else None,
        created_at=t.created_at
    ) for t in tickets]


@router.get("/bookings", response_model=List[BookingResponse])
def list_bookings(
    organization_id: str,
    customer_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Booking).filter(
        Booking.organization_id == uuid.UUID(organization_id)
    )
    
    if customer_id:
        query = query.filter(Booking.customer_id == uuid.UUID(customer_id))
    
    bookings = query.all()
    
    return [BookingResponse(
        id=str(b.id),
        customer_id=str(b.customer_id),
        service=b.service,
        date=b.date,
        start_time=b.start_time,
        end_time=b.end_time,
        status=b.status.value,
        notes=b.notes,
        created_at=b.created_at
    ) for b in bookings]
