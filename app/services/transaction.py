from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import date
from typing import Optional

from app.models.transaction import Transaction


def create_transaction(db: Session, user_id: int, amount: float, type: str,
                       category: str, txn_date: date, description: str = "") -> Transaction:
    txn = Transaction(
        user_id=user_id,
        amount=amount,
        type=type,
        category=category,
        date=txn_date,
        description=description
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


def get_transactions(db: Session, category: Optional[str] = None,
                     type: Optional[str] = None, start_date: Optional[date] = None,
                     end_date: Optional[date] = None, page: int = 1,
                     per_page: int = 20) -> dict:
    query = db.query(Transaction)

    if category:
        query = query.filter(Transaction.category == category)
    if type:
        query = query.filter(Transaction.type == type)
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)

    total = query.count()
    transactions = query.order_by(Transaction.date.desc()).offset(
        (page - 1) * per_page
    ).limit(per_page).all()

    return {
        "transactions": transactions,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }


def get_transaction_by_id(db: Session, txn_id: int) -> Transaction:
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    return txn


def update_transaction(db: Session, txn_id: int, update_data: dict) -> Transaction:
    txn = get_transaction_by_id(db, txn_id)
    for key, value in update_data.items():
        if value is not None:
            setattr(txn, key, value)
    db.commit()
    db.refresh(txn)
    return txn


def delete_transaction(db: Session, txn_id: int) -> dict:
    txn = get_transaction_by_id(db, txn_id)
    db.delete(txn)
    db.commit()
    return {"detail": "Transaction deleted successfully"}
