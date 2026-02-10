"""
Transaction API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionSummary
)
from app.agents.orchestrator import get_orchestrator, TaskType

router = APIRouter(prefix="/transactions", tags=["Transactions"])


# For MVP, use a default user (user_id=1)
DEFAULT_USER_ID = 1


async def ensure_default_user(db: Session):
    """Ensure default user exists for MVP."""
    user = db.query(User).filter(User.id == DEFAULT_USER_ID).first()
    if not user:
        user = User(id=DEFAULT_USER_ID, email="demo@example.com", name="Demo User")
        db.add(user)
        db.commit()
    return user


@router.post("/", response_model=TransactionResponse)
async def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new transaction.
    
    If category is not provided, it will be auto-classified by AI.
    """
    await ensure_default_user(db)
    
    # Create transaction object
    db_transaction = Transaction(
        user_id=DEFAULT_USER_ID,
        amount=transaction.amount,
        currency=transaction.currency,
        transaction_type=transaction.transaction_type,
        description=transaction.description,
        category=transaction.category,
        merchant_name=transaction.merchant_name,
        is_recurring=transaction.is_recurring,
        notes=transaction.notes,
        source=transaction.source,
        transaction_date=transaction.transaction_date
    )
    
    # Auto-classify if no category provided
    if not transaction.category:
        orchestrator = get_orchestrator()
        classification = await orchestrator.process({
            "task_type": TaskType.CLASSIFY_TRANSACTION,
            "payload": {
                "description": transaction.description,
                "amount": transaction.amount,
                "transaction_type": transaction.transaction_type
            }
        })
        
        db_transaction.category = classification.get("category", "Other")
        db_transaction.classification_confidence = classification.get("confidence", 0.0)
        db_transaction.merchant_name = classification.get("merchant_name") or transaction.merchant_name
    
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    
    return db_transaction


@router.get("/", response_model=list[TransactionResponse])
async def list_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    category: Optional[str] = None,
    transaction_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """List transactions with optional filters."""
    query = db.query(Transaction).filter(Transaction.user_id == DEFAULT_USER_ID)
    
    if category:
        query = query.filter(Transaction.category == category)
    
    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type)
    
    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)
    
    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)
    
    transactions = query.order_by(Transaction.transaction_date.desc()).offset(skip).limit(limit).all()
    return transactions


@router.get("/summary", response_model=TransactionSummary)
async def get_transaction_summary(
    period: str = Query("month", regex="^(week|month|year)$"),
    db: Session = Depends(get_db)
):
    """Get summary of transactions for a period."""
    now = datetime.utcnow()
    
    if period == "week":
        start_date = now - timedelta(days=7)
    elif period == "month":
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    else:  # year
        start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    
    transactions = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= start_date
    ).all()
    
    total_income = sum(t.amount for t in transactions if t.transaction_type == "credit")
    total_expenses = sum(t.amount for t in transactions if t.transaction_type == "debit")
    
    category_breakdown = {}
    for t in transactions:
        if t.transaction_type == "debit":
            cat = t.category or "Other"
            category_breakdown[cat] = category_breakdown.get(cat, 0) + t.amount
    
    return TransactionSummary(
        total_income=total_income,
        total_expenses=total_expenses,
        net_savings=total_income - total_expenses,
        category_breakdown=category_breakdown,
        transaction_count=len(transactions),
        period=period
    )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Get a specific transaction by ID."""
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == DEFAULT_USER_ID
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return transaction


@router.patch("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: int,
    update: TransactionUpdate,
    db: Session = Depends(get_db)
):
    """Update a transaction (e.g., correct category)."""
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == DEFAULT_USER_ID
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    update_data = update.model_dump(exclude_unset=True)
    
    # Track if user corrected the category
    if "category" in update_data and update_data["category"] != transaction.category:
        transaction.is_user_corrected = True
    
    for key, value in update_data.items():
        setattr(transaction, key, value)
    
    db.commit()
    db.refresh(transaction)
    
    return transaction


@router.delete("/{transaction_id}")
async def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Delete a transaction."""
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == DEFAULT_USER_ID
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    db.delete(transaction)
    db.commit()
    
    return {"message": "Transaction deleted successfully"}
