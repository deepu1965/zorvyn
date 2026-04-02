from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.models.user import User
from app.models.transaction import Transaction
from app.routes import auth, users, transactions, analytics


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Finance Tracking System",
    description="A backend API for managing financial records, user roles, and analytics",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(transactions.router)
app.include_router(analytics.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Finance Tracking System API",
        "docs": "/docs",
        "version": "1.0.0"
    }
