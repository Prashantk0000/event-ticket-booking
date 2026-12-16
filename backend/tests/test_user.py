import pytest
from sqlalchemy.exc import IntegrityError


def test_create_user(db_session):
    from app.models.user import User

    user = User(
        name="Prashant",
        email="prashant@example.com",
        password_hash="sample_hash",
    )

    db_session.add(user)
    db_session.flush()

    assert user.id is not None
    assert user.name == "Prashant"
    assert user.email == "prashant@example.com"
    assert user.created_at is not None


def test_default_user_role(db_session):
    from app.models.user import User, UserRole

    user = User(
        name="Rahul",
        email="rahul@example.com",
        password_hash="sample_hash",
    )

    db_session.add(user)
    db_session.flush()

    assert user.role == UserRole.USER


def test_duplicate_email_not_allowed(db_session):
    from app.models.user import User

    user1 = User(
        name="Amit",
        email="amit@example.com",
        password_hash="sample_hash",
    )

    user2 = User(
        name="Amit Kumar",
        email="amit@example.com",
        password_hash="another_hash",
    )

    db_session.add(user1)
    db_session.flush()

    db_session.add(user2)

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()