from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db
import pytest

from app.database import (
    Base,
    create_db_engine,
    create_session_factory,
)


@pytest.fixture
def db_session():
    engine = create_db_engine(testing=True)

    if engine.url.database != "event_booking_test":
        raise RuntimeError("Expected the test database")

    Base.metadata.create_all(engine)

    connection = engine.connect()
    transaction = connection.begin()

    session_factory = create_session_factory(connection)
    session = session_factory(
        join_transaction_mode="create_savepoint"
    )

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()
@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)