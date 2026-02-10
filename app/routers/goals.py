"""
Goal API routes.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.goal import Goal
from app.schemas.goal import GoalCreate, GoalUpdate, GoalResponse, GoalContribution

router = APIRouter(prefix="/goals", tags=["Goals"])

DEFAULT_USER_ID = 1


@router.post("/", response_model=GoalResponse)
async def create_goal(goal: GoalCreate, db: Session = Depends(get_db)):
    """Create a new financial goal."""
    db_goal = Goal(
        user_id=DEFAULT_USER_ID,
        name=goal.name,
        description=goal.description,
        target_amount=goal.target_amount,
        current_amount=goal.current_amount,
        currency=goal.currency,
        target_date=goal.target_date
    )
    
    # Calculate suggested monthly contribution if target date exists
    if goal.target_date:
        months_remaining = max(
            (goal.target_date.year - datetime.utcnow().year) * 12 +
            (goal.target_date.month - datetime.utcnow().month),
            1
        )
        remaining = goal.target_amount - goal.current_amount
        db_goal.suggested_monthly_contribution = remaining / months_remaining
        db_goal.on_track = True  # Initially on track
    
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    
    return db_goal


@router.get("/", response_model=list[GoalResponse])
async def list_goals(
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """List all goals."""
    query = db.query(Goal).filter(Goal.user_id == DEFAULT_USER_ID)
    
    if active_only:
        query = query.filter(Goal.is_active == True)
    
    goals = query.order_by(Goal.created_at.desc()).all()
    return goals


@router.get("/{goal_id}", response_model=GoalResponse)
async def get_goal(goal_id: int, db: Session = Depends(get_db)):
    """Get a specific goal by ID."""
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == DEFAULT_USER_ID
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    return goal


@router.patch("/{goal_id}", response_model=GoalResponse)
async def update_goal(
    goal_id: int,
    update: GoalUpdate,
    db: Session = Depends(get_db)
):
    """Update a goal."""
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == DEFAULT_USER_ID
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    update_data = update.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(goal, key, value)
    
    # Recalculate suggested contribution if target changed
    if goal.target_date:
        months_remaining = max(
            (goal.target_date.year - datetime.utcnow().year) * 12 +
            (goal.target_date.month - datetime.utcnow().month),
            1
        )
        remaining = goal.target_amount - goal.current_amount
        goal.suggested_monthly_contribution = remaining / months_remaining
    
    # Check if completed
    if goal.current_amount >= goal.target_amount and not goal.is_completed:
        goal.is_completed = True
        goal.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(goal)
    
    return goal


@router.post("/{goal_id}/contribute", response_model=GoalResponse)
async def add_contribution(
    goal_id: int,
    contribution: GoalContribution,
    db: Session = Depends(get_db)
):
    """Add a contribution to a goal."""
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == DEFAULT_USER_ID
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    if goal.is_completed:
        raise HTTPException(status_code=400, detail="Goal is already completed")
    
    goal.current_amount += contribution.amount
    
    # Check if completed
    if goal.current_amount >= goal.target_amount:
        goal.is_completed = True
        goal.completed_at = datetime.utcnow()
    
    # Update on_track status
    if goal.target_date and goal.suggested_monthly_contribution:
        # Simple on_track check: are we at expected progress?
        total_months = max(
            (goal.target_date.year - goal.created_at.year) * 12 +
            (goal.target_date.month - goal.created_at.month),
            1
        )
        months_elapsed = max(
            (datetime.utcnow().year - goal.created_at.year) * 12 +
            (datetime.utcnow().month - goal.created_at.month),
            1
        )
        expected_progress = (months_elapsed / total_months) * goal.target_amount
        goal.on_track = goal.current_amount >= expected_progress * 0.9  # 90% of expected
    
    db.commit()
    db.refresh(goal)
    
    return goal


@router.delete("/{goal_id}")
async def delete_goal(goal_id: int, db: Session = Depends(get_db)):
    """Delete a goal."""
    goal = db.query(Goal).filter(
        Goal.id == goal_id,
        Goal.user_id == DEFAULT_USER_ID
    ).first()
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    db.delete(goal)
    db.commit()
    
    return {"message": "Goal deleted successfully"}
