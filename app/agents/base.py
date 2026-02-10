"""
Base Agent class for all AI agents.
"""
from abc import ABC, abstractmethod
from typing import Any, Optional
from datetime import datetime
import uuid
from app.agents.llm_client import get_llm_client, LLMClient


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    
    Each agent has:
    - A name and description
    - Access to the LLM client
    - Short-term memory (conversation context)
    - Ability to process inputs and generate outputs
    """
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.llm: LLMClient = get_llm_client()
        self.short_term_memory: list[dict] = []
        self.created_at = datetime.utcnow()
        self.agent_id = str(uuid.uuid4())
    
    @abstractmethod
    async def process(self, input_data: Any, context: Optional[dict] = None) -> Any:
        """
        Process input and return output.
        
        Args:
            input_data: The input to process
            context: Optional context from other agents or the orchestrator
            
        Returns:
            The processed output
        """
        pass
    
    def add_to_memory(self, role: str, content: str):
        """Add a message to short-term memory."""
        self.short_term_memory.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Keep memory bounded (last 20 messages)
        if len(self.short_term_memory) > 20:
            self.short_term_memory = self.short_term_memory[-20:]
    
    def clear_memory(self):
        """Clear short-term memory."""
        self.short_term_memory = []
    
    def get_system_prompt(self) -> str:
        """
        Get the system prompt for this agent.
        Override in subclasses for specific prompts.
        """
        return f"""You are {self.name}, an AI assistant specialized in personal finance.
{self.description}

Always be helpful, accurate, and transparent about your limitations.
When providing financial insights, always explain your reasoning.
Never provide investment advice or make guarantees about financial outcomes."""
    
    def build_messages(
        self,
        user_message: str,
        include_memory: bool = True
    ) -> list[dict]:
        """Build message list for LLM call."""
        messages = [{"role": "system", "content": self.get_system_prompt()}]
        
        if include_memory:
            for mem in self.short_term_memory:
                messages.append({
                    "role": mem["role"],
                    "content": mem["content"]
                })
        
        messages.append({"role": "user", "content": user_message})
        return messages
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(name='{self.name}')>"
