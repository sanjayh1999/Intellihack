"""
Insight schemas for AI-generated financial insights.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal


class InsightResponse(BaseModel):
    """Schema for a financial insight."""
    id: str
    type: Literal["anomaly", "trend", "opportunity", "warning", "achievement"]
    title: str
    description: str
    impact_score: float = Field(..., ge=1, le=10)  # 1-10 importance
    recommendation: Optional[str] = None
    confidence: float = Field(..., ge=0, le=1)
    category: Optional[str] = None  # Related category
    related_transactions: Optional[list[int]] = None  # Transaction IDs
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Explainability
    explanation: str  # How the insight was derived
    data_period: str  # What period was analyzed


class InsightList(BaseModel):
    """List of insights with metadata."""
    insights: list[InsightResponse]
    analysis_period: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
