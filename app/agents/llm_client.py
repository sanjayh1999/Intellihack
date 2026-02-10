"""
LLM Client for OpenAI and Ollama integration.
"""
import json
from typing import Optional
from openai import OpenAI
import httpx
from app.config import get_settings

settings = get_settings()


class LLMClient:
    """Unified LLM client supporting OpenAI and Ollama."""
    
    def __init__(self):
        self.provider = settings.llm_provider
        
        if self.provider == "openai":
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.model = settings.openai_model
        else:
            self.ollama_base_url = settings.ollama_base_url
            self.model = settings.ollama_model
    
    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        json_mode: bool = False
    ) -> str:
        """
        Send a chat completion request.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
            json_mode: If True, request JSON output
            
        Returns:
            The assistant's response text
        """
        if self.provider == "openai":
            return await self._openai_chat(messages, temperature, max_tokens, json_mode)
        else:
            return await self._ollama_chat(messages, temperature, max_tokens, json_mode)
    
    async def _openai_chat(
        self,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
        json_mode: bool
    ) -> str:
        """OpenAI chat completion."""
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    
    async def _ollama_chat(
        self,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
        json_mode: bool
    ) -> str:
        """Ollama chat completion."""
        async with httpx.AsyncClient() as client:
            payload = {
                "model": self.model,
                "messages": messages,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                },
                "stream": False
            }
            
            if json_mode:
                payload["format"] = "json"
            
            response = await client.post(
                f"{self.ollama_base_url}/api/chat",
                json=payload,
                timeout=120.0
            )
            response.raise_for_status()
            return response.json()["message"]["content"]


# Singleton instance
_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Get or create LLM client singleton."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
