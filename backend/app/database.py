import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Support DATABASE_URL env var (PostgreSQL in prod, SQLite in dev)
DATABASE_URL = os.environ.get("DATABASE_URL", "")

if DATABASE_URL:
    # Railway PostgreSQL uses postgres:// but SQLAlchemy needs postgresql://
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    connect_args = {}
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    db_path = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "..", "agent_eval.db"))
    DATABASE_URL = f"sqlite:///{os.path.abspath(db_path)}"
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
