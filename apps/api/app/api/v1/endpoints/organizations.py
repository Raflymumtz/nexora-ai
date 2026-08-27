"""
Organization Endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.schemas.organization import OrganizationResponse, OrganizationMemberResponse
from app.models.organization import Organization, OrganizationMember
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[OrganizationResponse])
def list_organizations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    memberships = db.query(OrganizationMember).filter(
        OrganizationMember.user_id == current_user.id,
        OrganizationMember.is_active == True
    ).all()
    
    org_ids = [m.organization_id for m in memberships]
    orgs = db.query(Organization).filter(Organization.id.in_(org_ids)).all()
    
    return [OrganizationResponse(
        id=str(org.id),
        name=org.name,
        slug=org.slug,
        logo_url=org.logo_url,
        website=org.website,
        description=org.description,
        is_active=org.is_active,
        created_at=org.created_at
    ) for org in orgs]


@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    import uuid
    org = db.query(Organization).filter(Organization.id == uuid.UUID(organization_id)).first()
    if not org:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    
    return OrganizationResponse(
        id=str(org.id),
        name=org.name,
        slug=org.slug,
        logo_url=org.logo_url,
        website=org.website,
        description=org.description,
        is_active=org.is_active,
        created_at=org.created_at
    )


@router.get("/{organization_id}/members", response_model=List[OrganizationMemberResponse])
def list_members(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    import uuid
    members = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == uuid.UUID(organization_id)
    ).all()
    
    return [OrganizationMemberResponse(
        id=str(m.id),
        organization_id=str(m.organization_id),
        user_id=str(m.user_id),
        role=m.role.value,
        is_active=m.is_active,
        created_at=m.created_at
    ) for m in members]
