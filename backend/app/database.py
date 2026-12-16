import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


class Base(DeclarativeBase):
    pass


def create_db_engine(testing: bool = False):
    key = "TEST_DATABASE_URL" if testing else "DATABASE_URL"

    database_url = os.getenv(key)

    if not database_url:
        raise ValueError(f"{key} is not configured")

    if not testing:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://", "postgresql+psycopg://", 1
            )
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://", "postgresql+psycopg://", 1
            )

    return create_engine(database_url, pool_pre_ping=True)


def create_session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False)


engine = create_db_engine()

SessionLocal = create_session_factory(engine)


def get_db():
    with SessionLocal() as session:
        yield session