"""
Database session and engine setup.

Schema is managed with Alembic migrations. SQLite is the default for
local development; set DATABASE_URL to a PostgreSQL URL for deployment
(no code changes needed).
"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./security_dashboard.db")


def _create_engine():

    if DATABASE_URL.startswith("sqlite"):
        connect_args = {"check_same_thread": False}

        if DATABASE_URL in ("sqlite://", "sqlite:///:memory:"):
            return create_engine(
                DATABASE_URL,
                connect_args=connect_args,
                poolclass=StaticPool,
            )

        return create_engine(DATABASE_URL, connect_args=connect_args)

    return create_engine(DATABASE_URL)


engine = _create_engine()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a database session.

    The session is always closed, including on exceptions.
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
