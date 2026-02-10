"""
Budget API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.budget import Budget
from app.models.transaction import Transaction
from app.schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
    BudgetOverview
)

router = APIRouter(prefix="/budgets", tags=["Budgets"])

DEFAULT_USER_ID = 1


def get_current_period() -> str:
    """Get current period in YYYY-MM format."""
    return datetime.utcnow().strftime("%Y-%m")


def calculate_spent_amount(db: Session, user_id: int, category: str, period: str) -> float:
    """Calculate total spent in a category for a period."""
    year, month = map(int, period.split("-"))
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id,
        Transaction.category == category,
        Transaction.transaction_type == "debit",
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date < end_date
    ).all()
    
    return sum(t.amount for t in transactions)


@router.post("/", response_model=BudgetResponse)
async def create_budget(budget: BudgetCreate, db: Session = Depends(get_db)):
    """Create a new budget for a category."""
    # Check if budget already exists for this category and period
    existing = db.query(Budget).filter(
        Budget.user_id == DEFAULT_USER_ID,
        Budget.category == budget.category,
        Budget.period == budget.period
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Budget for {budget.category} already exists for {budget.period}"
        )
    
    db_budget = Budget(
        user_id=DEFAULT_USER_ID,
        category=budget.category,
        allocated_amount=budget.allocated_amount,
        currency=budget.currency,
        period=budget.period
    )
    
    # Calculate current spending
    db_budget.spent_amount = calculate_spent_amount(
        db, DEFAULT_USER_ID, budget.category, budget.period
    )
    
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    
    return db_budget


@router.get("/", response_model=list[BudgetResponse])
async def list_budgets(
    period: str = Query(default=None, pattern=r"^\d{4}-\d{2}$"),
    db: Session = Depends(get_db)
):
    """List all budgets for a period (defaults to current month)."""
    if not period:
        period = get_current_period()
    
    budgets = db.query(Budget).filter(
        Budget.user_id == DEFAULT_USER_ID,
        Budget.period == period
    ).all()
    
    # Update spent amounts
    for budget in budgets:
        budget.spent_amount = calculate_spent_amount(
            db, DEFAULT_USER_ID, budget.category, budget.period
        )
    
    db.commit()
    
    return budgets


@router.get("/overview", response_model=BudgetOverview)
async def get_budget_overview(
    period: str = Query(default=None, pattern=r"^\d{4}-\d{2}$"),
    db: Session = Depends(get_db)
):
    """Get overview of all budgets with spending analysis."""
    if not period:
        period = get_current_period()
    
    budgets = db.query(Budget).filter(
        Budget.user_id == DEFAULT_USER_ID,
        Budget.period == period
    ).all()
    
    # Update spent amounts and calculate totals
    total_allocated = 0
    total_spent = 0
    budgeted_categories = set()
    
    for budget in budgets:
        budget.spent_amount = calculate_spent_amount(
            db, DEFAULT_USER_ID, budget.category, budget.period
        )
        total_allocated += budget.allocated_amount
        total_spent += budget.spent_amount
        budgeted_categories.add(budget.category)
    
    db.commit()
    
    # Calculate unbudgeted spending
    year, month = map(int, period.split("-"))
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
    all_expenses = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_type == "debit",
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date < end_date
    ).all()
    
    unbudgeted_spending = sum(
        t.amount for t in all_expenses
        if t.category not in budgeted_categories
    )
    
    return BudgetOverview(
        period=period,
        total_allocated=total_allocated,
        total_spent=total_spent,
        total_remaining=total_allocated - total_spent,
        budgets=budgets,
        unbudgeted_spending=unbudgeted_spending
    )


@router.get("/{budget_id}", response_model=BudgetResponse)
async def get_budget(budget_id: int, db: Session = Depends(get_db)):
    """Get a specific budget by ID."""
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == DEFAULT_USER_ID
    ).first()
    
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    # Update spent amount
    budget.spent_amount = calculate_spent_amount(
        db, DEFAULT_USER_ID, budget.category, budget.period
    )
    db.commit()
    
    return budget


@router.patch("/{budget_id}", response_model=BudgetResponse)
async def update_budget(
    budget_id: int,
    update: BudgetUpdate,
    db: Session = Depends(get_db)
):
    """Update a budget allocation."""
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == DEFAULT_USER_ID
    ).first()
    
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    if update.allocated_amount is not None:
        budget.allocated_amount = update.allocated_amount
    
    db.commit()
    db.refresh(budget)
    
    return budget


@router.delete("/{budget_id}")
async def delete_budget(budget_id: int, db: Session = Depends(get_db)):
    """Delete a budget."""
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == DEFAULT_USER_ID
    ).first()
    
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    db.delete(budget)
    db.commit()
    
    return {"message": "Budget deleted successfully"}
