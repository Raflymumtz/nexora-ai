"""
AI Agent Service using LangGraph
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
import uuid
import json

from app.models.ai_agent import AIAgent
from app.services.llm_provider import get_llm_provider
from app.services.rag_service import RAGService
from app.services.tools import ToolRegistry


class AIAgentService:
    def __init__(self, db: Session, agent: AIAgent):
        self.db = db
        self.agent = agent
        self.llm = get_llm_provider(agent.model_provider, agent.model)
        self.rag = RAGService(db)
        self.tools = ToolRegistry(db, agent.organization_id)
    
    def process_message(
        self,
        message: str,
        conversation_id: uuid.UUID,
        customer_id: uuid.UUID,
        conversation_history: List[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        conversation_history = conversation_history or []
        
        search_results = self.rag.search(
            query=message,
            organization_id=self.agent.organization_id,
            top_k=5
        )
        
        context = self.rag.build_context(search_results)
        sources = self.rag.format_sources(search_results)
        
        messages = [
            {"role": "system", "content": self._build_system_prompt(context)}
        ]
        
        for msg in conversation_history[-10:]:
            messages.append(msg)
        
        messages.append({"role": "user", "content": message})
        
        try:
            response = self.llm.generate(
                messages=messages,
                temperature=self.agent.temperature
            )
            
            confidence = self._calculate_confidence(search_results)
            
            should_escalate = confidence < self.agent.confidence_threshold
            
            return {
                "response": response,
                "confidence": confidence,
                "sources": sources,
                "should_escalate": should_escalate,
                "retrieval_chunks": len(search_results),
                "model": self.agent.model,
                "provider": self.agent.model_provider
            }
        except Exception as e:
            return {
                "response": self.agent.fallback_message or "I apologize, but I'm having trouble processing your request. Let me connect you with a human agent.",
                "confidence": 0.0,
                "sources": [],
                "should_escalate": True,
                "error": str(e)
            }
    
    def _build_system_prompt(self, context: str) -> str:
        prompt = self.agent.system_prompt
        
        if context:
            prompt += f"\n\n{context}"
        
        prompt += "\n\nIf you cannot answer based on the provided knowledge, clearly state that you don't have that information and offer to escalate to a human agent."
        
        return prompt
    
    def _calculate_confidence(self, search_results: List[Dict[str, Any]]) -> float:
        if not search_results:
            return 0.0
        
        avg_similarity = sum(r['similarity'] for r in search_results) / len(search_results)
        return avg_similarity
    
    def stream_message(
        self,
        message: str,
        conversation_id: uuid.UUID,
        customer_id: uuid.UUID,
        conversation_history: List[Dict[str, str]] = None
    ):
        conversation_history = conversation_history or []
        
        search_results = self.rag.search(
            query=message,
            organization_id=self.agent.organization_id,
            top_k=5
        )
        
        context = self.rag.build_context(search_results)
        
        messages = [
            {"role": "system", "content": self._build_system_prompt(context)}
        ]
        
        for msg in conversation_history[-10:]:
            messages.append(msg)
        
        messages.append({"role": "user", "content": message})
        
        try:
            for chunk in self.llm.generate_stream(
                messages=messages,
                temperature=self.agent.temperature
            ):
                yield chunk
        except Exception as e:
            yield self.agent.fallback_message or "I apologize, but I'm having trouble processing your request."
