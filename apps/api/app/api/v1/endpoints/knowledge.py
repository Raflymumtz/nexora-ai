"""
Knowledge Base Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid
import os

from app.db.session import get_db
from app.models.knowledge import KnowledgeBase, Document, DocumentStatus
from app.core.dependencies import get_current_user
from app.models.user import User
from app.core.config import settings

router = APIRouter()


class KnowledgeBaseCreate(BaseModel):
    name: str
    description: Optional[str] = None


class KnowledgeBaseResponse(BaseModel):
    id: str
    organization_id: str
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentResponse(BaseModel):
    id: str
    knowledge_base_id: str
    organization_id: str
    file_name: str
    file_type: str
    file_size: int
    status: str
    error_message: Optional[str]
    total_chunks: int
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/bases", response_model=List[KnowledgeBaseResponse])
def list_knowledge_bases(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bases = db.query(KnowledgeBase).filter(
        KnowledgeBase.organization_id == uuid.UUID(organization_id)
    ).all()
    
    return [KnowledgeBaseResponse(
        id=str(kb.id),
        organization_id=str(kb.organization_id),
        name=kb.name,
        description=kb.description,
        is_active=kb.is_active,
        created_at=kb.created_at
    ) for kb in bases]


@router.post("/bases", response_model=KnowledgeBaseResponse)
def create_knowledge_base(
    organization_id: str,
    kb_data: KnowledgeBaseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    kb = KnowledgeBase(
        organization_id=uuid.UUID(organization_id),
        name=kb_data.name,
        description=kb_data.description,
    )
    db.add(kb)
    db.commit()
    db.refresh(kb)
    
    return KnowledgeBaseResponse(
        id=str(kb.id),
        organization_id=str(kb.organization_id),
        name=kb.name,
        description=kb.description,
        is_active=kb.is_active,
        created_at=kb.created_at
    )


@router.get("/bases/{knowledge_base_id}/documents", response_model=List[DocumentResponse])
def list_documents(
    organization_id: str,
    knowledge_base_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    docs = db.query(Document).filter(
        Document.knowledge_base_id == uuid.UUID(knowledge_base_id),
        Document.organization_id == uuid.UUID(organization_id)
    ).all()
    
    return [DocumentResponse(
        id=str(d.id),
        knowledge_base_id=str(d.knowledge_base_id),
        organization_id=str(d.organization_id),
        file_name=d.file_name,
        file_type=d.file_type,
        file_size=d.file_size,
        status=d.status.value,
        error_message=d.error_message,
        total_chunks=d.total_chunks,
        created_at=d.created_at
    ) for d in docs]


@router.post("/bases/{knowledge_base_id}/documents", response_model=DocumentResponse)
async def upload_document(
    organization_id: str,
    knowledge_base_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds maximum allowed size"
        )
    
    allowed_types = [".pdf", ".docx", ".txt", ".md"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file_ext} not supported"
        )
    
    upload_dir = os.path.join(settings.UPLOAD_DIR, str(organization_id), str(knowledge_base_id))
    os.makedirs(upload_dir, exist_ok=True)
    
    file_id = uuid.uuid4()
    file_path = os.path.join(upload_dir, f"{file_id}{file_ext}")
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    document = Document(
        knowledge_base_id=uuid.UUID(knowledge_base_id),
        organization_id=uuid.UUID(organization_id),
        file_name=file.filename,
        file_type=file_ext,
        file_size=len(content),
        file_path=file_path,
        status=DocumentStatus.UPLOADED,
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    
    return DocumentResponse(
        id=str(document.id),
        knowledge_base_id=str(document.knowledge_base_id),
        organization_id=str(document.organization_id),
        file_name=document.file_name,
        file_type=document.file_type,
        file_size=document.file_size,
        status=document.status.value,
        error_message=document.error_message,
        total_chunks=document.total_chunks,
        created_at=document.created_at
    )
