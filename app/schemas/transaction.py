from pydantic import BaseModel, Field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0)
    type: TransactionType
    category: str = Field(..., min_length=1, max_length=50)
    date: date
    description: Optional[str] = Field(default="", max_length=255)


class TransactionUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    type: Optional[TransactionType] = None
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    date: Optional[date] = None
    description: Optional[str] = Field(default=None, max_length=255)


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    type: str
    category: str
    date: date
    description: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
