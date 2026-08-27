"""
Demo Data Seeding Script
Creates sample data for demonstration purposes
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.models.organization import Organization, OrganizationMember, Role
from app.models.customer import Customer
from app.models.business import Product, Order, OrderItem, OrderStatus
from app.models.knowledge import KnowledgeBase
from app.models.ai_agent import AIAgent, AIMode
from app.core.security import get_password_hash
import uuid


def seed_demo_data(db: Session):
    print("🌱 Seeding demo data...")
    
    # Create demo user
    demo_user = User(
        email="demo@nexora.local",
        hashed_password=get_password_hash("demo123"),
        full_name="Demo User",
        is_verified=True,
        is_active=True
    )
    db.add(demo_user)
    db.flush()
    print("✓ Created demo user (demo@nexora.local / demo123)")
    
    # Create demo organization
    demo_org = Organization(
        name="Nexora Demo Store",
        slug="nexora-demo-store",
        description="Demo e-commerce business"
    )
    db.add(demo_org)
    db.flush()
    print("✓ Created demo organization")
    
    # Add user to organization
    membership = OrganizationMember(
        organization_id=demo_org.id,
        user_id=demo_user.id,
        role=Role.OWNER
    )
    db.add(membership)
    print("✓ Added user to organization")
    
    # Create demo customers
    customers_data = [
        {"name": "Alice Johnson", "email": "alice@example.com", "phone": "+1234567890"},
        {"name": "Bob Smith", "email": "bob@example.com", "phone": "+1234567891"},
        {"name": "Carol White", "email": "carol@example.com", "phone": "+1234567892"},
    ]
    
    customers = []
    for data in customers_data:
        customer = Customer(
            organization_id=demo_org.id,
            **data
        )
        db.add(customer)
        customers.append(customer)
    db.flush()
    print(f"✓ Created {len(customers)} demo customers")
    
    # Create demo products
    products_data = [
        {"sku": "PROD-001", "name": "Wireless Headphones", "description": "Premium noise-canceling headphones", "price": 199.99, "stock": 50},
        {"sku": "PROD-002", "name": "Smart Watch", "description": "Fitness tracking smartwatch", "price": 299.99, "stock": 30},
        {"sku": "PROD-003", "name": "Laptop Stand", "description": "Ergonomic aluminum laptop stand", "price": 49.99, "stock": 100},
        {"sku": "PROD-004", "name": "USB-C Hub", "description": "7-in-1 USB-C hub adapter", "price": 39.99, "stock": 75},
        {"sku": "PROD-005", "name": "Wireless Mouse", "description": "Ergonomic wireless mouse", "price": 29.99, "stock": 120},
    ]
    
    products = []
    for data in products_data:
        product = Product(
            organization_id=demo_org.id,
            **data
        )
        db.add(product)
        products.append(product)
    db.flush()
    print(f"✓ Created {len(products)} demo products")
    
    # Create demo orders
    order = Order(
        organization_id=demo_org.id,
        customer_id=customers[0].id,
        order_number="ORD-10001",
        status=OrderStatus.SHIPPED,
        subtotal=199.99,
        shipping=10.00,
        total=209.99,
        tracking_number="TRK123456789",
        courier="FastShip Express"
    )
    db.add(order)
    db.flush()
    
    order_item = OrderItem(
        order_id=order.id,
        product_id=products[0].id,
        quantity=1,
        price=199.99,
        subtotal=199.99
    )
    db.add(order_item)
    print("✓ Created demo orders")
    
    # Create knowledge base
    kb = KnowledgeBase(
        organization_id=demo_org.id,
        name="Customer Support Knowledge",
        description="Policies, FAQs, and product information"
    )
    db.add(kb)
    db.flush()
    print("✓ Created demo knowledge base")
    
    # Create AI Agent
    agent = AIAgent(
        organization_id=demo_org.id,
        name="Customer Support Agent",
        description="Handles general customer inquiries",
        system_prompt="""You are a helpful customer support agent for Nexora Demo Store. 
You assist customers with:
- Product information and recommendations
- Order status and tracking
- Shipping and return policies
- General inquiries

Be polite, professional, and helpful. If you don't know an answer, offer to escalate to a human agent.
Always cite your sources when providing information from the knowledge base.""",
        model_provider="openai",
        model="gpt-4",
        temperature=0.7,
        language="en",
        confidence_threshold=0.7,
        mode=AIMode.AUTOPILOT
    )
    db.add(agent)
    print("✓ Created demo AI agent")
    
    db.commit()
    print("\n✅ Demo data seeded successfully!")
    print("\n🔐 Demo Credentials:")
    print("   Email: demo@nexora.local")
    print("   Password: demo123")
    print("\n⚠️  This is DEMO data only. Remove before production deployment.")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_demo_data(db)
    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()
