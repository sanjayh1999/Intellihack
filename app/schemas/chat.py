"""
Chat schemas for conversational AI interface.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal


class ChatRequest(BaseModel):
    """Schema for chat request."""
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = None  # For multi-turn conversations


class ChatResponse(BaseModel):
    """Schema for chat response."""
    response: str
    conversation_id: str
    intent: Optional[str] = None  # Detected intent (query, command, etc.)
    entities: Optional[dict] = None  # Extracted entities
    actions_taken: Optional[list[str]] = None  # Any actions performed
    suggestions: Optional[list[str]] = None  # Suggested follow-up questions
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Source attribution for transparency
    data_sources: Optional[list[str]] = None  # What data was used


class ConversationMessage(BaseModel):
    """Single message in a conversation."""
    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
