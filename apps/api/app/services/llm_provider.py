"""
LLM Provider Abstraction
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from app.core.config import settings


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, messages: List[Dict[str, str]], **kwargs) -> str:
        pass
    
    @abstractmethod
    def generate_stream(self, messages: List[Dict[str, str]], **kwargs):
        pass


class OpenAIProvider(LLMProvider):
    def __init__(self, model: str = "gpt-4", api_key: Optional[str] = None):
        from openai import OpenAI
        self.model = model
        self.client = OpenAI(api_key=api_key or settings.OPENAI_API_KEY)
    
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.7, **kwargs) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            **kwargs
        )
        return response.choices[0].message.content
    
    def generate_stream(self, messages: List[Dict[str, str]], temperature: float = 0.7, **kwargs):
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            stream=True,
            **kwargs
        )
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class AnthropicProvider(LLMProvider):
    def __init__(self, model: str = "claude-3-5-sonnet-20241022", api_key: Optional[str] = None):
        from anthropic import Anthropic
        self.model = model
        self.client = Anthropic(api_key=api_key or settings.ANTHROPIC_API_KEY)
    
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.7, **kwargs) -> str:
        system_msg = next((m["content"] for m in messages if m["role"] == "system"), None)
        chat_messages = [m for m in messages if m["role"] != "system"]
        
        response = self.client.messages.create(
            model=self.model,
            system=system_msg or "",
            messages=chat_messages,
            temperature=temperature,
            max_tokens=4096,
            **kwargs
        )
        return response.content[0].text
    
    def generate_stream(self, messages: List[Dict[str, str]], temperature: float = 0.7, **kwargs):
        system_msg = next((m["content"] for m in messages if m["role"] == "system"), None)
        chat_messages = [m for m in messages if m["role"] != "system"]
        
        with self.client.messages.stream(
            model=self.model,
            system=system_msg or "",
            messages=chat_messages,
            temperature=temperature,
            max_tokens=4096,
            **kwargs
        ) as stream:
            for text in stream.text_stream:
                yield text


class GeminiProvider(LLMProvider):
    def __init__(self, model: str = "gemini-pro", api_key: Optional[str] = None):
        import google.generativeai as genai
        self.model = model
        genai.configure(api_key=api_key or settings.GOOGLE_AI_API_KEY)
        self.client = genai.GenerativeModel(model)
    
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.7, **kwargs) -> str:
        prompt = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
        response = self.client.generate_content(
            prompt,
            generation_config={"temperature": temperature}
        )
        return response.text
    
    def generate_stream(self, messages: List[Dict[str, str]], temperature: float = 0.7, **kwargs):
        prompt = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
        response = self.client.generate_content(
            prompt,
            generation_config={"temperature": temperature},
            stream=True
        )
        for chunk in response:
            if chunk.text:
                yield chunk.text


def get_llm_provider(provider: str, model: str) -> LLMProvider:
    if provider == "openai":
        return OpenAIProvider(model=model)
    elif provider == "anthropic":
        return AnthropicProvider(model=model)
    elif provider == "gemini":
        return GeminiProvider(model=model)
    else:
        raise ValueError(f"Unknown provider: {provider}")
