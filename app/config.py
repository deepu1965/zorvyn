import os


SECRET_KEY = os.getenv("SECRET_KEY", "f7a8b2c9d1e04f5a6b3c7d8e9f0a1b2c3d4e5f6a7b8c9d0")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finance.db")
