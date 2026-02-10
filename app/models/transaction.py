"""
Transaction model for financial transactions.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Transaction(Base):
    """Financial transaction model."""
    
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Transaction details
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="INR")
    transaction_type = Column(String(20), nullable=False)  # "credit" or "debit"
    
    # Description and categorization
    description = Column(String(500), nullable=False)
    category = Column(String(100), nullable=True)  # AI-classified or user-set
    subcategory = Column(String(100), nullable=True)
    merchant_name = Column(String(255), nullable=True)
    
    # Classification metadata
    classification_confidence = Column(Float, nullable=True)  # 0.0 - 1.0
    is_user_corrected = Column(Boolean, default=False)
    
    # Flags
    is_recurring = Column(Boolean, default=False)
    is_flagged = Column(Boolean, default=False)  # For anomalies
    
    # Source information
    source = Column(String(50), default="manual")  # "manual", "sms", "bank_api", "import"
    external_id = Column(String(255), nullable=True)  # ID from external source
    
    # Timestamps
    transaction_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    
    def __repr__(self):
        return f"<Transaction(id={self.id}, amount={self.amount}, category='{self.category}')>"
    
    @property
    def is_expense(self) -> bool:
        """Check if transaction is an expense (debit)."""
        return self.transaction_type == "debit"
    
    @property
    def is_income(self) -> bool:
        """Check if transaction is income (credit)."""
        return self.transaction_type == "credit"
