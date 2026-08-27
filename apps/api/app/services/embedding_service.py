"""
Embedding Service
"""
from typing import List
from app.core.config import settings


class EmbeddingService:
    def __init__(self, provider: str = "openai", model: str = "text-embedding-3-small"):
        self.provider = provider
        self.model = model
        
        if provider == "openai":
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    def get_embedding(self, text: str) -> List[float]:
        if self.provider == "openai":
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            return response.data[0].embedding
        else:
            raise ValueError(f"Unknown embedding provider: {self.provider}")
    
    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        if self.provider == "openai":
            response = self.client.embeddings.create(
                model=self.model,
                input=texts
            )
            return [item.embedding for item in response.data]
        else:
            raise ValueError(f"Unknown embedding provider: {self.provider}")


embedding_service = EmbeddingService(
    provider=settings.EMBEDDING_PROVIDER,
    model=settings.EMBEDDING_MODEL
)
