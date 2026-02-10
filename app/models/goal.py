"""
Goal model for financial goals tracking.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, date
from app.database import Base


class Goal(Base):
    """Financial goal model."""
    
    __tablename__ = "goals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Goal details
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, default=0.0)
    currency = Column(String(10), default="INR")
    
    # Timeline
    target_date = Column(DateTime, nullable=True)
    
    # Status
    is_completed = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # AI projections
    projected_completion_date = Column(DateTime, nullable=True)
    suggested_monthly_contribution = Column(Float, nullable=True)
    on_track = Column(Boolean, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="goals")
    
    def __repr__(self):
        return f"<Goal(id={self.id}, name='{self.name}', progress={self.progress_percentage:.1f}%)>"
    
    @property
    def progress_percentage(self) -> float:
        """Calculate goal progress percentage."""
        if self.target_amount == 0:
            return 0.0
        return min((self.current_amount / self.target_amount) * 100, 100.0)
    
    @property
    def remaining_amount(self) -> float:
        """Calculate remaining amount to reach goal."""
        return max(self.target_amount - self.current_amount, 0.0)
    
    @property
    def days_remaining(self) -> int | None:
        """Calculate days remaining until target date."""
        if not self.target_date:
            return None
        delta = self.target_date.date() - date.today()
        return max(delta.days, 0)
