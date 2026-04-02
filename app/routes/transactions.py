from fastapi import APIRouter, Depends, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional
import csv
import io
import json

from app.database import get_db
from app.schemas.transaction import TransactionCreate, TransactionUpdate, TransactionResponse
from app.services.transaction import (
    create_transaction, get_transactions, get_transaction_by_id,
    update_transaction, delete_transaction
)
from app.dependencies import get_current_user, require_role
from app.models.user import User


router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/", response_model=TransactionResponse, status_code=201)
def create(
    data: TransactionCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    return create_transaction(
        db, current_user.id, data.amount, data.type.value,
        data.category, data.date, data.description
    )


@router.get("/")
def list_transactions(
    category: Optional[str] = None,
    type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    page: int = 1,
    per_page: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = get_transactions(db, category, type, start_date, end_date, page, per_page)
    result["transactions"] = [
        TransactionResponse.model_validate(t) for t in result["transactions"]
    ]
    return result


@router.get("/export/csv")
def export_csv(
    current_user: User = Depends(require_role("analyst")),
    db: Session = Depends(get_db)
):
    result = get_transactions(db, per_page=10000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "user_id", "amount", "type", "category", "date", "description"])
    for txn in result["transactions"]:
        writer.writerow([txn.id, txn.user_id, txn.amount, txn.type, txn.category, txn.date, txn.description])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=transactions.csv"}
    )


@router.get("/export/json")
def export_json(
    current_user: User = Depends(require_role("analyst")),
    db: Session = Depends(get_db)
):
    result = get_transactions(db, per_page=10000)
    transactions = [TransactionResponse.model_validate(t).model_dump(mode="json") for t in result["transactions"]]
    json_output = json.dumps(transactions, indent=2, default=str)
    return StreamingResponse(
        iter([json_output]),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=transactions.json"}
    )


@router.post("/import/csv")
def import_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    content = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))
    imported = 0
    errors = []

    for i, row in enumerate(reader, start=1):
        try:
            create_transaction(
                db,
                user_id=current_user.id,
                amount=float(row["amount"]),
                type=row["type"],
                category=row["category"],
                txn_date=date.fromisoformat(row["date"]),
                description=row.get("description", "")
            )
            imported += 1
        except Exception as e:
            errors.append({"row": i, "error": str(e)})

    return {"imported": imported, "errors": errors}


@router.get("/{txn_id}", response_model=TransactionResponse)
def get_one(
    txn_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_transaction_by_id(db, txn_id)


@router.put("/{txn_id}", response_model=TransactionResponse)
def update(
    txn_id: int,
    data: TransactionUpdate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    update_data = data.model_dump(exclude_unset=True)
    if "type" in update_data and update_data["type"] is not None:
        update_data["type"] = update_data["type"].value
    return update_transaction(db, txn_id, update_data)


@router.delete("/{txn_id}")
def delete(
    txn_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    return delete_transaction(db, txn_id)
