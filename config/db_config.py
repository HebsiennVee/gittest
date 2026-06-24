import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# =========================
# READ FROM ENV
# =========================
DB_HOST = os.getenv("Storage_DB_HOST")
DB_USER = os.getenv("Storage_DB_USER")
DB_PASS = os.getenv("Storage_DB_PASS")
DB_NAME = os.getenv("Storage_DB_NAME")

# =========================
# MYSQL CONNECTION STRING
# =========================
DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
)

# =========================
# ENGINE
# =========================
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600
)

# =========================
# SESSION
# =========================
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# =========================
# FASTAPI DEPENDENCY
# =========================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()