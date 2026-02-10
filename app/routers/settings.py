"""
Settings/Profile API routes.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.user import User

router = APIRouter(prefix="/settings", tags=["Settings"])

DEFAULT_USER_ID = 1


class IncomeSettings(BaseModel):
    """Income settings update schema."""
    monthly_income: float = Field(..., ge=0, description="Monthly income/salary")


class SettingsResponse(BaseModel):
    """Settings response schema."""
    monthly_income: float
    currency: str
    name: str

    class Config:
        from_attributes = True


async def ensure_default_user(db: Session) -> User:
    """Ensure default user exists and return it."""
    user = db.query(User).filter(User.id == DEFAULT_USER_ID).first()
    if not user:
        user = User(id=DEFAULT_USER_ID, email="demo@example.com", name="Demo User")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


@router.get("/", response_model=SettingsResponse)
async def get_settings(db: Session = Depends(get_db)):
    """Get current user settings."""
    user = await ensure_default_user(db)
    return SettingsResponse(
        monthly_income=user.monthly_income or 0.0,
        currency=user.currency,
        name=user.name
    )


@router.patch("/income", response_model=SettingsResponse)
async def update_income(
    settings: IncomeSettings,
    db: Session = Depends(get_db)
):
    """Update monthly income setting."""
    user = await ensure_default_user(db)
    user.monthly_income = settings.monthly_income
    db.commit()
    db.refresh(user)
    
    return SettingsResponse(
        monthly_income=user.monthly_income,
        currency=user.currency,
        name=user.name
    )
