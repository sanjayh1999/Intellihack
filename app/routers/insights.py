"""
Insights API routes.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.transaction import Transaction
from app.models.budget import Budget
from app.schemas.insight import InsightResponse, InsightList
from app.agents.orchestrator import get_orchestrator, TaskType

router = APIRouter(prefix="/insights", tags=["Insights"])

DEFAULT_USER_ID = 1


@router.get("/", response_model=InsightList)
async def get_insights(
    period: str = Query("month", regex="^(week|month)$"),
    db: Session = Depends(get_db)
):
    """
    Get AI-generated financial insights.
    
    Analyzes your spending patterns and generates actionable insights.
    """
    now = datetime.utcnow()
    
    if period == "week":
        from datetime import timedelta
        start_date = now - timedelta(days=7)
        period_label = "this week"
    else:
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        period_label = "this month"
    
    # Get transactions
    transactions = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= start_date
    ).all()
    
    # Get budgets
    budget_period = now.strftime("%Y-%m")
    budgets = db.query(Budget).filter(
        Budget.user_id == DEFAULT_USER_ID,
        Budget.period == budget_period
    ).all()
    
    # Convert to dicts for agent
    tx_dicts = [
        {
            "id": t.id,
            "amount": t.amount,
            "category": t.category,
            "transaction_type": t.transaction_type,
            "description": t.description,
            "transaction_date": t.transaction_date.isoformat()
        }
        for t in transactions
    ]
    
    budget_dicts = [
        {
            "category": b.category,
            "allocated_amount": b.allocated_amount,
            "spent_amount": b.spent_amount
        }
        for b in budgets
    ]
    
    # Generate insights through orchestrator
    orchestrator = get_orchestrator()
    insights = await orchestrator.process({
        "task_type": TaskType.GENERATE_INSIGHTS,
        "payload": {
            "transactions": tx_dicts,
            "budgets": budget_dicts,
            "period": period_label
        }
    })
    
    return InsightList(
        insights=insights,
        analysis_period=period_label
    )
