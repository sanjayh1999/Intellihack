"""
Goal schemas for API requests/responses.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class GoalBase(BaseModel):
    """Base goal schema."""
    name: str = Field(..., min_length=1, max_length=255)
    target_amount: float = Field(..., gt=0)
    currency: str = "INR"


class GoalCreate(GoalBase):
    """Schema for creating a goal."""
    description: Optional[str] = None
    target_date: Optional[datetime] = None
    current_amount: float = 0.0


class GoalUpdate(BaseModel):
    """Schema for updating a goal."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    target_amount: Optional[float] = Field(None, gt=0)
    current_amount: Optional[float] = Field(None, ge=0)
    target_date: Optional[datetime] = None
    is_active: Optional[bool] = None


class GoalContribution(BaseModel):
    """Schema for adding contribution to a goal."""
    amount: float = Field(..., gt=0)


class GoalResponse(GoalBase):
    """Schema for goal response."""
    id: int
    user_id: int
    description: Optional[str]
    current_amount: float
    target_date: Optional[datetime]
    progress_percentage: float
    remaining_amount: float
    days_remaining: Optional[int]
    is_completed: bool
    is_active: bool
    on_track: Optional[bool]
    projected_completion_date: Optional[datetime]
    suggested_monthly_contribution: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True
