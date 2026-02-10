"""
User schemas for API requests/responses.
"""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    name: str
    currency: str = "INR"


class UserCreate(UserBase):
    """Schema for creating a user."""
    password: Optional[str] = None


class UserUpdate(BaseModel):
    """Schema for updating a user."""
    name: Optional[str] = None
    currency: Optional[str] = None
    notification_enabled: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    is_active: bool
    notification_enabled: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
