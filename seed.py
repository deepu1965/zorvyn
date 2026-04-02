from datetime import date, datetime, timezone
from app.database import engine, Base, SessionLocal
from app.models.user import User
from app.models.transaction import Transaction
from app.services.auth import hash_password


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(User).first():
        print("Database already has data. Skipping seed.")
        db.close()
        return

    admin = User(
        username="admin",
        email="admin@finance.com",
        hashed_password=hash_password("admin123"),
        role="admin",
        created_at=datetime.now(timezone.utc)
    )
    analyst = User(
        username="analyst",
        email="analyst@finance.com",
        hashed_password=hash_password("analyst123"),
        role="analyst",
        created_at=datetime.now(timezone.utc)
    )
    viewer = User(
        username="viewer",
        email="viewer@finance.com",
        hashed_password=hash_password("viewer123"),
        role="viewer",
        created_at=datetime.now(timezone.utc)
    )

    db.add_all([admin, analyst, viewer])
    db.commit()

    transactions = [
        Transaction(user_id=1, amount=50000, type="income", category="salary", date=date(2026, 1, 1), description="January salary"),
        Transaction(user_id=1, amount=50000, type="income", category="salary", date=date(2026, 2, 1), description="February salary"),
        Transaction(user_id=1, amount=50000, type="income", category="salary", date=date(2026, 3, 1), description="March salary"),
        Transaction(user_id=1, amount=12000, type="income", category="freelance", date=date(2026, 1, 15), description="Web dev project"),
        Transaction(user_id=1, amount=8000, type="income", category="freelance", date=date(2026, 3, 10), description="Logo design work"),
        Transaction(user_id=1, amount=15000, type="expense", category="rent", date=date(2026, 1, 5), description="January rent"),
        Transaction(user_id=1, amount=15000, type="expense", category="rent", date=date(2026, 2, 5), description="February rent"),
        Transaction(user_id=1, amount=15000, type="expense", category="rent", date=date(2026, 3, 5), description="March rent"),
        Transaction(user_id=1, amount=3500, type="expense", category="groceries", date=date(2026, 1, 10), description="Weekly groceries"),
        Transaction(user_id=1, amount=4200, type="expense", category="groceries", date=date(2026, 2, 12), description="Monthly grocery haul"),
        Transaction(user_id=1, amount=2800, type="expense", category="groceries", date=date(2026, 3, 8), description="Essentials"),
        Transaction(user_id=1, amount=1200, type="expense", category="utilities", date=date(2026, 1, 20), description="Electricity bill"),
        Transaction(user_id=1, amount=1500, type="expense", category="utilities", date=date(2026, 2, 18), description="Electricity and water"),
        Transaction(user_id=1, amount=999, type="expense", category="subscriptions", date=date(2026, 1, 1), description="Spotify and Netflix"),
        Transaction(user_id=1, amount=2500, type="expense", category="transport", date=date(2026, 1, 25), description="Uber rides"),
        Transaction(user_id=1, amount=5000, type="expense", category="shopping", date=date(2026, 2, 14), description="New headphones"),
        Transaction(user_id=1, amount=8500, type="expense", category="education", date=date(2026, 3, 1), description="Online course"),
        Transaction(user_id=1, amount=3000, type="expense", category="food", date=date(2026, 2, 20), description="Restaurant dinners"),
        Transaction(user_id=1, amount=1800, type="expense", category="food", date=date(2026, 3, 15), description="Cafe and snacks"),
        Transaction(user_id=1, amount=5000, type="income", category="investment", date=date(2026, 2, 28), description="Dividend payout"),
    ]

    db.add_all(transactions)
    db.commit()
    db.close()
    print("Seed data inserted successfully!")
    print("Users created: admin/admin123, analyst/analyst123, viewer/viewer123")


if __name__ == "__main__":
    seed()
