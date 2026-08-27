"""
AI Agent Tools
"""
from typing import Dict, Any, List
from sqlalchemy.orm import Session
import uuid

from app.models.business import Product, Order, Ticket, Booking
from app.models.customer import Customer


class ToolRegistry:
    def __init__(self, db: Session, organization_id: uuid.UUID):
        self.db = db
        self.organization_id = organization_id
    
    def get_customer(self, customer_id: str) -> Dict[str, Any]:
        customer = self.db.query(Customer).filter(
            Customer.id == uuid.UUID(customer_id),
            Customer.organization_id == self.organization_id
        ).first()
        
        if not customer:
            return {"error": "Customer not found"}
        
        return {
            "id": str(customer.id),
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone
        }
    
    def search_products(self, query: str) -> List[Dict[str, Any]]:
        products = self.db.query(Product).filter(
            Product.organization_id == self.organization_id,
            Product.name.ilike(f"%{query}%")
        ).limit(5).all()
        
        return [
            {
                "id": str(p.id),
                "sku": p.sku,
                "name": p.name,
                "price": p.price,
                "stock": p.stock
            }
            for p in products
        ]
    
    def get_product(self, product_id: str) -> Dict[str, Any]:
        product = self.db.query(Product).filter(
            Product.id == uuid.UUID(product_id),
            Product.organization_id == self.organization_id
        ).first()
        
        if not product:
            return {"error": "Product not found"}
        
        return {
            "id": str(product.id),
            "sku": product.sku,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock
        }
    
    def get_order_status(self, order_number: str) -> Dict[str, Any]:
        order = self.db.query(Order).filter(
            Order.order_number == order_number,
            Order.organization_id == self.organization_id
        ).first()
        
        if not order:
            return {"error": "Order not found"}
        
        return {
            "order_number": order.order_number,
            "status": order.status.value,
            "total": order.total,
            "tracking_number": order.tracking_number,
            "courier": order.courier,
            "created_at": order.created_at.isoformat()
        }
    
    def create_ticket(
        self,
        customer_id: str,
        subject: str,
        description: str,
        conversation_id: str = None
    ) -> Dict[str, Any]:
        from app.models.business import TicketPriority, TicketStatus
        import secrets
        
        ticket = Ticket(
            organization_id=self.organization_id,
            customer_id=uuid.UUID(customer_id),
            conversation_id=uuid.UUID(conversation_id) if conversation_id else None,
            ticket_number=f"TKT-{secrets.token_hex(4).upper()}",
            subject=subject,
            description=description,
            priority=TicketPriority.NORMAL,
            status=TicketStatus.OPEN
        )
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        
        return {
            "ticket_number": ticket.ticket_number,
            "subject": ticket.subject,
            "status": ticket.status.value
        }
