import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine


env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


def create_db_engine(testing: bool = False):
    key = "TEST_DATABASE_URL" if testing else "DATABASE_URL"

    database_url = os.getenv(key)

    if not database_url:
        raise ValueError(f"{key} is not configured")

    return create_engine(database_url, pool_pre_ping=True)