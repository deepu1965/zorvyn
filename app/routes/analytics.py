from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.transaction import TransactionResponse
from app.services.analytics import (
    get_summary, get_category_breakdown, get_monthly_totals, get_recent_activity
)
from app.dependencies import get_current_user, require_role
from app.models.user import User


router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary")
def summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_summary(db)


@router.get("/categories")
def categories(
    current_user: User = Depends(require_role("analyst")),
    db: Session = Depends(get_db)
):
    return get_category_breakdown(db)


@router.get("/monthly")
def monthly(
    current_user: User = Depends(require_role("analyst")),
    db: Session = Depends(get_db)
):
    return get_monthly_totals(db)


@router.get("/recent")
def recent(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    transactions = get_recent_activity(db)
    return [TransactionResponse.model_validate(t) for t in transactions]
