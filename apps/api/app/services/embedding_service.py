"""
Embedding Service
"""
from typing import List, Optional
from app.core.config import settings


class EmbeddingService:
    def __init__(self, provider: str = "openai", model: str = "text-embedding-3-small"):
        self.provider = provider
        self.model = model
        self._client: Optional[object] = None

    @property
    def client(self):
        # Created on first use, not at import time — this module is
        # instantiated as a singleton below, so an eager client would
        # require an OPENAI_API_KEY just to import the app at all, even
        # for deployments using Anthropic/Gemini exclusively.
        if self._client is None:
            if self.provider == "openai":
                from openai import OpenAI
                self._client = OpenAI(api_key=settings.OPENAI_API_KEY)
            else:
                raise ValueError(f"Unknown embedding provider: {self.provider}")
        return self._client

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
