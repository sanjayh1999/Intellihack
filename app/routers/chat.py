"""
Chat API routes for conversational AI interface.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.goal import Goal
from app.schemas.chat import ChatRequest, ChatResponse
from app.agents.orchestrator import get_orchestrator, TaskType

router = APIRouter(prefix="/chat", tags=["Chat"])

DEFAULT_USER_ID = 1


def get_user_context(db: Session) -> dict:
    """Gather user's financial context for the chat agent."""
    now = datetime.utcnow()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # Get this month's transactions
    transactions = db.query(Transaction).filter(
        Transaction.user_id == DEFAULT_USER_ID,
        Transaction.transaction_date >= start_of_month
    ).all()
    
    # Calculate summary
    total_income = sum(t.amount for t in transactions if t.transaction_type == "credit")
    total_expenses = sum(t.amount for t in transactions if t.transaction_type == "debit")
    
    category_breakdown = {}
    for t in transactions:
        if t.transaction_type == "debit":
            cat = t.category or "Other"
            category_breakdown[cat] = category_breakdown.get(cat, 0) + t.amount
    
    # Get budgets
    period = now.strftime("%Y-%m")
    budgets = db.query(Budget).filter(
        Budget.user_id == DEFAULT_USER_ID,
        Budget.period == period
    ).all()
    
    # Get active goals
    goals = db.query(Goal).filter(
        Goal.user_id == DEFAULT_USER_ID,
        Goal.is_active == True
    ).all()
    
    return {
        "summary": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": total_income - total_expenses,
            "savings_rate": ((total_income - total_expenses) / total_income * 100) if total_income > 0 else 0
        },
        "category_breakdown": category_breakdown,
        "budgets": [
            {
                "category": b.category,
                "allocated_amount": b.allocated_amount,
                "spent_amount": b.spent_amount
            }
            for b in budgets
        ],
        "goals": [
            {
                "name": g.name,
                "target_amount": g.target_amount,
                "current_amount": g.current_amount
            }
            for g in goals
        ]
    }


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Send a message to the financial assistant.
    
    The assistant can answer questions about your finances,
    provide insights, and help with budgeting decisions.
    """
    # Get user's financial context
    context = get_user_context(db)
    
    # Process through orchestrator
    orchestrator = get_orchestrator()
    response = await orchestrator.process({
        "task_type": TaskType.CHAT,
        "payload": {
            "message": request.message,
            "conversation_id": request.conversation_id,
            "user_data": context
        }
    })
    
    return response


@router.post("/new")
async def new_conversation():
    """Start a new conversation (clears context)."""
    orchestrator = get_orchestrator()
    conversation_id = orchestrator.conversational_agent.new_conversation()
    
    return {
        "conversation_id": conversation_id,
        "message": "New conversation started. How can I help you with your finances?"
    }
