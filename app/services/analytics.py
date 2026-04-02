from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from app.models.transaction import Transaction


def get_summary(db: Session) -> dict:
    total_income = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.type == "income"
    ).scalar()

    total_expenses = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.type == "expense"
    ).scalar()

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "balance": round(total_income - total_expenses, 2)
    }


def get_category_breakdown(db: Session) -> list[dict]:
    results = db.query(
        Transaction.category,
        Transaction.type,
        func.sum(Transaction.amount).label("total"),
        func.count(Transaction.id).label("count")
    ).group_by(Transaction.category, Transaction.type).all()

    breakdown = []
    for row in results:
        breakdown.append({
            "category": row.category,
            "type": row.type,
            "total": round(row.total, 2),
            "count": row.count
        })

    return breakdown


def get_monthly_totals(db: Session) -> list[dict]:
    results = db.query(
        extract("year", Transaction.date).label("year"),
        extract("month", Transaction.date).label("month"),
        Transaction.type,
        func.sum(Transaction.amount).label("total")
    ).group_by("year", "month", Transaction.type).order_by("year", "month").all()

    monthly = []
    for row in results:
        monthly.append({
            "year": int(row.year),
            "month": int(row.month),
            "type": row.type,
            "total": round(row.total, 2)
        })

    return monthly


def get_recent_activity(db: Session, limit: int = 10) -> list[Transaction]:
    return db.query(Transaction).order_by(
        Transaction.date.desc(), Transaction.created_at.desc()
    ).limit(limit).all()
