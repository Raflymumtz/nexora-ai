"""
RAG (Retrieval-Augmented Generation) Service
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
import uuid

from app.models.knowledge import DocumentChunk, DocumentEmbedding, Document
from app.services.embedding_service import embedding_service


class RAGService:
    def __init__(self, db: Session):
        self.db = db
    
    def search(
        self,
        query: str,
        organization_id: uuid.UUID,
        knowledge_base_ids: Optional[List[uuid.UUID]] = None,
        top_k: int = 5,
        similarity_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        query_embedding = embedding_service.get_embedding(query)
        
        embedding_str = f"[{','.join(map(str, query_embedding))}]"
        
        sql = text("""
            SELECT 
                dc.id,
                dc.content,
                dc.chunk_index,
                dc.page_number,
                d.file_name,
                d.id as document_id,
                1 - (de.embedding <=> :query_embedding::vector) as similarity
            FROM document_embeddings de
            JOIN document_chunks dc ON de.chunk_id = dc.id
            JOIN documents d ON dc.document_id = d.id
            WHERE de.organization_id = :organization_id
            AND 1 - (de.embedding <=> :query_embedding::vector) >= :similarity_threshold
        """)
        
        params = {
            "query_embedding": embedding_str,
            "organization_id": str(organization_id),
            "similarity_threshold": similarity_threshold
        }
        
        if knowledge_base_ids:
            sql = text(str(sql) + " AND d.knowledge_base_id = ANY(:knowledge_base_ids)")
            params["knowledge_base_ids"] = [str(kb_id) for kb_id in knowledge_base_ids]
        
        sql = text(str(sql) + " ORDER BY similarity DESC LIMIT :top_k")
        params["top_k"] = top_k
        
        results = self.db.execute(sql, params).fetchall()
        
        return [
            {
                "chunk_id": str(row[0]),
                "content": row[1],
                "chunk_index": row[2],
                "page_number": row[3],
                "file_name": row[4],
                "document_id": str(row[5]),
                "similarity": float(row[6])
            }
            for row in results
        ]
    
    def build_context(self, search_results: List[Dict[str, Any]]) -> str:
        if not search_results:
            return ""
        
        context = "Relevant knowledge:\n\n"
        for idx, result in enumerate(search_results, 1):
            context += f"[Source {idx}] {result['file_name']}"
            if result['page_number']:
                context += f" (Page {result['page_number']})"
            context += f"\n{result['content']}\n\n"
        
        return context
    
    def format_sources(self, search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        sources = []
        seen = set()
        
        for result in search_results:
            key = (result['document_id'], result['page_number'])
            if key not in seen:
                sources.append({
                    "document_id": result['document_id'],
                    "file_name": result['file_name'],
                    "page_number": result['page_number'],
                    "similarity": result['similarity']
                })
                seen.add(key)
        
        return sources
