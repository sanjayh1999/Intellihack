"""
Budget model for category-based budgets.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Budget(Base):
    """Monthly budget allocation model."""
    
    __tablename__ = "budgets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Budget details
    category = Column(String(100), nullable=False)
    allocated_amount = Column(Float, nullable=False)
    currency = Column(String(10), default="INR")
    
    # Period (YYYY-MM format for monthly budgets)
    period = Column(String(7), nullable=False)  # e.g., "2026-02"
    
    # Tracking
    spent_amount = Column(Float, default=0.0)
    
    # AI suggestions (optional)
    suggested_amount = Column(Float, nullable=True)
    suggestion_reason = Column(String(500), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="budgets")
    
    def __repr__(self):
        return f"<Budget(id={self.id}, category='{self.category}', period='{self.period}')>"
    
    @property
    def remaining_amount(self) -> float:
        """Calculate remaining budget."""
        return self.allocated_amount - self.spent_amount
    
    @property
    def utilization_percentage(self) -> float:
        """Calculate budget utilization percentage."""
        if self.allocated_amount == 0:
            return 0.0
        return (self.spent_amount / self.allocated_amount) * 100
    
    @property
    def is_over_budget(self) -> bool:
        """Check if budget is exceeded."""
        return self.spent_amount > self.allocated_amount
