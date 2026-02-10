"""
Transaction schemas for API requests/responses.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal


class TransactionBase(BaseModel):
    """Base transaction schema."""
    amount: float = Field(..., gt=0, description="Transaction amount (positive)")
    description: str = Field(..., min_length=1, max_length=500)
    transaction_type: Literal["credit", "debit"]
    transaction_date: datetime = Field(default_factory=datetime.utcnow)
    currency: str = "INR"


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction."""
    category: Optional[str] = None  # Will be AI-classified if not provided
    merchant_name: Optional[str] = None
    is_recurring: bool = False
    notes: Optional[str] = None
    source: str = "manual"


class TransactionUpdate(BaseModel):
    """Schema for updating a transaction."""
    amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    category: Optional[str] = None
    subcategory: Optional[str] = None
    merchant_name: Optional[str] = None
    is_recurring: Optional[bool] = None
    notes: Optional[str] = None


class TransactionResponse(TransactionBase):
    """Schema for transaction response."""
    id: int
    user_id: int
    category: Optional[str]
    subcategory: Optional[str]
    merchant_name: Optional[str]
    classification_confidence: Optional[float]
    is_user_corrected: bool
    is_recurring: bool
    is_flagged: bool
    source: str
    notes: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class TransactionSummary(BaseModel):
    """Summary of transactions for a period."""
    total_income: float
    total_expenses: float
    net_savings: float
    category_breakdown: dict[str, float]
    transaction_count: int
    period: str
