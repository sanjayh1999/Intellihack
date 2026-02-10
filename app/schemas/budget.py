"""
Budget schemas for API requests/responses.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class BudgetBase(BaseModel):
    """Base budget schema."""
    category: str = Field(..., min_length=1, max_length=100)
    allocated_amount: float = Field(..., gt=0)
    period: str = Field(..., pattern=r"^\d{4}-\d{2}$")  # YYYY-MM format
    currency: str = "INR"


class BudgetCreate(BudgetBase):
    """Schema for creating a budget."""
    pass


class BudgetUpdate(BaseModel):
    """Schema for updating a budget."""
    allocated_amount: Optional[float] = Field(None, gt=0)


class BudgetResponse(BudgetBase):
    """Schema for budget response."""
    id: int
    user_id: int
    spent_amount: float
    remaining_amount: float
    utilization_percentage: float
    is_over_budget: bool
    suggested_amount: Optional[float]
    suggestion_reason: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class BudgetOverview(BaseModel):
    """Overview of all budgets for a period."""
    period: str
    total_allocated: float
    total_spent: float
    total_remaining: float
    budgets: list[BudgetResponse]
    unbudgeted_spending: float
