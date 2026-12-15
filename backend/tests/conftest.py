from fastapi.testclient import TestClient

from app.models.user import User, UserRole
from app.security import hash_password
from app.token import create_access_token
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
        
@pytest.fixture
def normal_user(db_session):
    user = User(
        name="Test User",
        email="user@example.com",
        password_hash=hash_password("Test@12345"),
        role=UserRole.USER,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def admin_user(db_session):
    user = User(
        name="Test Admin",
        email="admin@example.com",
        password_hash=hash_password("Test@12345"),
        role=UserRole.ADMIN,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def admin_headers(admin_user):
    token = create_access_token(admin_user.id)

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def user_headers(normal_user):
    token = create_access_token(normal_user.id)

    return {
        "Authorization": f"Bearer {token}"
    }    