"""
Background Tasks for Document Processing
"""
from sqlalchemy.orm import Session
import uuid

from app.db.session import SessionLocal
from app.models.knowledge import Document, DocumentChunk, DocumentEmbedding, DocumentStatus
from app.services.document_processor import document_processor
from app.services.embedding_service import embedding_service


def process_document(document_id: str):
    db = SessionLocal()
    try:
        document = db.query(Document).filter(Document.id == uuid.UUID(document_id)).first()
        if not document:
            return
        
        document.status = DocumentStatus.PROCESSING
        db.commit()
        
        text = document_processor.extract_text(document.file_path, document.file_type)
        
        chunks = document_processor.chunk_text(text)
        
        for chunk_data in chunks:
            chunk = DocumentChunk(
                document_id=document.id,
                organization_id=document.organization_id,
                chunk_index=chunk_data["index"],
                content=chunk_data["content"],
            )
            db.add(chunk)
            db.flush()
            
            embedding = embedding_service.get_embedding(chunk_data["content"])
            
            emb = DocumentEmbedding(
                chunk_id=chunk.id,
                organization_id=document.organization_id,
                embedding=embedding,
                model=embedding_service.model
            )
            db.add(emb)
        
        document.total_chunks = len(chunks)
        document.status = DocumentStatus.INDEXED
        db.commit()
        
    except Exception as e:
        if document:
            document.status = DocumentStatus.FAILED
            document.error_message = str(e)
            db.commit()
    finally:
        db.close()
