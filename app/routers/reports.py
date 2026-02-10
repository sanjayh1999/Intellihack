"""
Reports API routes for weekly/monthly reports and predictions.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional

from app.database import get_db
from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.user import User
from app.agents.prediction import PredictionAgent

router = APIRouter(prefix="/reports", tags=["Reports"])

DEFAULT_USER_ID = 1


@router.get("/weekly")
async def get_weekly_report(
    db: Session = Depends(get_db)
):
    """
    Generate weekly spending report with daily breakdown.
    """
    now = datetime.utcnow()
    week_start = now - timedelta(days=7)
    prev_week_start = week_start - timedelta(days=7)
    
    # Current week transactions
    current_txns = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= week_start,
        Transaction.transaction_type == "debit"
    ).all()
    
    # Previous week transactions (for comparison)
    prev_txns = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= prev_week_start,
        Transaction.transaction_date < week_start,
        Transaction.transaction_type == "debit"
    ).all()
    
    # Daily breakdown
    daily_spending = {}
    for i in range(7):
        day = week_start + timedelta(days=i)
        day_str = day.strftime("%a %d/%m")
        day_total = sum(
            t.amount for t in current_txns
            if t.transaction_date.date() == day.date()
        )
        daily_spending[day_str] = round(day_total, 2)
    
    # Category breakdown
    category_breakdown = {}
    for t in current_txns:
        cat = t.category or "Other"
        category_breakdown[cat] = category_breakdown.get(cat, 0) + t.amount
    
    # Top 5 expenses
    sorted_txns = sorted(current_txns, key=lambda x: x.amount, reverse=True)
    top_expenses = [
        {
            "description": t.description,
            "amount": t.amount,
            "category": t.category or "Other",
            "date": t.transaction_date.strftime("%d/%m/%Y")
        }
        for t in sorted_txns[:5]
    ]
    
    current_total = sum(t.amount for t in current_txns)
    prev_total = sum(t.amount for t in prev_txns)
    change_pct = ((current_total - prev_total) / prev_total * 100) if prev_total > 0 else 0
    
    return {
        "period": "Last 7 Days",
        "period_start": week_start.strftime("%d/%m/%Y"),
        "period_end": now.strftime("%d/%m/%Y"),
        "total_spent": round(current_total, 2),
        "prev_week_total": round(prev_total, 2),
        "change_pct": round(change_pct, 1),
        "daily_spending": daily_spending,
        "category_breakdown": category_breakdown,
        "top_expenses": top_expenses,
        "transaction_count": len(current_txns)
    }


@router.get("/monthly")
async def get_monthly_report(
    month: Optional[int] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """
    Generate monthly spending report with comparisons.
    """
    now = datetime.utcnow()
    target_month = month or now.month
    target_year = year or now.year
    
    # Current month range
    month_start = datetime(target_year, target_month, 1)
    if target_month == 12:
        month_end = datetime(target_year + 1, 1, 1)
    else:
        month_end = datetime(target_year, target_month + 1, 1)
    
    # Previous month range
    if target_month == 1:
        prev_month_start = datetime(target_year - 1, 12, 1)
    else:
        prev_month_start = datetime(target_year, target_month - 1, 1)
    prev_month_end = month_start
    
    # Current month transactions
    current_txns = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= month_start,
        Transaction.transaction_date < month_end
    ).all()
    
    # Previous month transactions
    prev_txns = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= prev_month_start,
        Transaction.transaction_date < prev_month_end
    ).all()
    
    # Income & expenses
    current_income = sum(t.amount for t in current_txns if t.transaction_type == "credit")
    current_expenses = sum(t.amount for t in current_txns if t.transaction_type == "debit")
    prev_income = sum(t.amount for t in prev_txns if t.transaction_type == "credit")
    prev_expenses = sum(t.amount for t in prev_txns if t.transaction_type == "debit")
    
    # Get monthly income setting
    user = db.query(User).filter(User.id == DEFAULT_USER_ID).first()
    monthly_income = getattr(user, 'monthly_income', 0) or 0
    if monthly_income > 0:
        current_income = max(current_income, monthly_income)
    
    # Category breakdown for current month
    category_breakdown = {}
    for t in current_txns:
        if t.transaction_type == "debit":
            cat = t.category or "Other"
            category_breakdown[cat] = category_breakdown.get(cat, 0) + t.amount
    
    # Previous month category breakdown
    prev_category_breakdown = {}
    for t in prev_txns:
        if t.transaction_type == "debit":
            cat = t.category or "Other"
            prev_category_breakdown[cat] = prev_category_breakdown.get(cat, 0) + t.amount
    
    # Category comparison
    all_cats = set(list(category_breakdown.keys()) + list(prev_category_breakdown.keys()))
    category_comparison = {}
    for cat in all_cats:
        current_amt = category_breakdown.get(cat, 0)
        prev_amt = prev_category_breakdown.get(cat, 0)
        change = ((current_amt - prev_amt) / prev_amt * 100) if prev_amt > 0 else 0
        category_comparison[cat] = {
            "current": round(current_amt, 2),
            "previous": round(prev_amt, 2),
            "change_pct": round(change, 1)
        }
    
    # Top 5 expenses
    debit_txns = [t for t in current_txns if t.transaction_type == "debit"]
    sorted_txns = sorted(debit_txns, key=lambda x: x.amount, reverse=True)
    top_expenses = [
        {
            "description": t.description,
            "amount": t.amount,
            "category": t.category or "Other",
            "date": t.transaction_date.strftime("%d/%m/%Y")
        }
        for t in sorted_txns[:5]
    ]
    
    # Budgets status
    budget_period = f"{target_year}-{target_month:02d}"
    budgets = db.query(Budget).filter(
        Budget.user_id == DEFAULT_USER_ID,
        Budget.period == budget_period
    ).all()
    
    budget_status = []
    for b in budgets:
        spent = category_breakdown.get(b.category, 0)
        budget_status.append({
            "category": b.category,
            "allocated": b.allocated_amount,
            "spent": round(spent, 2),
            "remaining": round(b.allocated_amount - spent, 2),
            "utilization_pct": round(spent / b.allocated_amount * 100, 1) if b.allocated_amount > 0 else 0
        })
    
    savings = current_income - current_expenses
    savings_rate = (savings / current_income * 100) if current_income > 0 else 0
    expense_change = ((current_expenses - prev_expenses) / prev_expenses * 100) if prev_expenses > 0 else 0
    
    return {
        "period": f"{datetime(target_year, target_month, 1).strftime('%B %Y')}",
        "income": round(current_income, 2),
        "expenses": round(current_expenses, 2),
        "savings": round(savings, 2),
        "savings_rate": round(savings_rate, 1),
        "prev_month_expenses": round(prev_expenses, 2),
        "expense_change_pct": round(expense_change, 1),
        "category_breakdown": category_breakdown,
        "category_comparison": category_comparison,
        "top_expenses": top_expenses,
        "budget_status": budget_status,
        "transaction_count": len(current_txns)
    }


@router.get("/prediction")
async def get_spending_prediction(
    db: Session = Depends(get_db)
):
    """
    Predict next month's spending based on historical patterns.
    Uses PredictionAgent for forecasting and trend analysis.
    """
    now = datetime.utcnow()
    
    # Collect last 3 months of data
    monthly_data = []
    for months_ago in range(3, 0, -1):
        # Calculate month range
        target_month = now.month - months_ago
        target_year = now.year
        while target_month <= 0:
            target_month += 12
            target_year -= 1
        
        month_start = datetime(target_year, target_month, 1)
        if target_month == 12:
            month_end = datetime(target_year + 1, 1, 1)
        else:
            month_end = datetime(target_year, target_month + 1, 1)
        
        txns = db.query(Transaction).filter(
            Transaction.user_id == DEFAULT_USER_ID,
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date < month_end,
            Transaction.transaction_type == "debit"
        ).all()
        
        # Build category breakdown for this month
        category_breakdown = {}
        for t in txns:
            cat = t.category or "Other"
            category_breakdown[cat] = category_breakdown.get(cat, 0) + t.amount
        
        total = sum(t.amount for t in txns)
        
        monthly_data.append({
            "month": f"{datetime(target_year, target_month, 1).strftime('%b %Y')}",
            "total_expenses": round(total, 2),
            "category_breakdown": category_breakdown,
            "transaction_count": len(txns)
        })
    
    # Also include current month
    current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    current_txns = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= current_month_start,
        Transaction.transaction_type == "debit"
    ).all()
    
    current_category = {}
    for t in current_txns:
        cat = t.category or "Other"
        current_category[cat] = current_category.get(cat, 0) + t.amount
    
    current_total = sum(t.amount for t in current_txns)
    monthly_data.append({
        "month": now.strftime("%b %Y"),
        "total_expenses": round(current_total, 2),
        "category_breakdown": current_category,
        "transaction_count": len(current_txns)
    })
    
    # Use PredictionAgent
    agent = PredictionAgent()
    result = await agent.process({
        "monthly_data": monthly_data
    })
    
    # Get user's monthly income for context
    user = db.query(User).filter(User.id == DEFAULT_USER_ID).first()
    monthly_income = getattr(user, 'monthly_income', 0) or 0
    
    result["monthly_income"] = monthly_income
    result["historical_data"] = monthly_data
    
    if monthly_income > 0:
        result["predicted_savings"] = round(monthly_income - result["total_predicted"], 2)
        result["predicted_savings_rate"] = round(
            (monthly_income - result["total_predicted"]) / monthly_income * 100, 1
        )
    
    return result
