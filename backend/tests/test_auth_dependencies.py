from datetime import timedelta

import pytest
from fastapi import HTTPException

from app.models.user import User, UserRole
from app.security import hash_password
from app.token import create_access_token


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


def test_get_current_user(client, normal_user):
    token = create_access_token(normal_user.id)

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == normal_user.email
    assert response.json()["role"] == "USER"
    assert "password_hash" not in response.json()


def test_missing_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_expired_token(client, normal_user):
    token = create_access_token(
        normal_user.id,
        expires_delta=timedelta(seconds=-10),
    )

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_nonexistent_user(client):
    token = create_access_token(user_id=999999)

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_normal_user_cannot_access_admin_action(normal_user):
    from app.dependencies import require_admin

    with pytest.raises(HTTPException) as exc:
        require_admin(normal_user)

    assert exc.value.status_code == 403


def test_admin_can_access_admin_action(admin_user):
    from app.dependencies import require_admin

    result = require_admin(admin_user)

    assert result.role == UserRole.ADMIN