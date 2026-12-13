from sqlalchemy import select

from app.models.user import User
from app.security import verify_password


def test_register_user(client, db_session):
    data = {
        "name": "Prashant Kumar",
        "email": "prashant@example.com",
        "password": "Test@12345",
    }

    response = client.post("/api/auth/register", json=data)

    assert response.status_code == 201

    result = response.json()

    assert result["id"] > 0
    assert result["name"] == data["name"]
    assert result["email"] == data["email"]
    assert result["role"] == "USER"

    assert "password" not in result
    assert "password_hash" not in result

    user = db_session.scalar(
        select(User).where(User.email == data["email"])
    )

    assert user is not None
    assert user.password_hash != data["password"]
    assert verify_password(data["password"], user.password_hash)


def test_duplicate_email(client):
    data = {
        "name": "Rahul",
        "email": "rahul@example.com",
        "password": "Test@12345",
    }

    first_response = client.post("/api/auth/register", json=data)
    assert first_response.status_code == 201

    response = client.post("/api/auth/register", json=data)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_invalid_email(client):
    data = {
        "name": "Amit",
        "email": "invalid-email",
        "password": "Test@12345",
    }

    response = client.post("/api/auth/register", json=data)

    assert response.status_code == 422


def test_short_password(client):
    data = {
        "name": "Amit",
        "email": "amit@example.com",
        "password": "123",
    }

    response = client.post("/api/auth/register", json=data)

    assert response.status_code == 422


def test_user_cannot_register_as_admin(client):
    data = {
        "name": "Prashant",
        "email": "admin@example.com",
        "password": "Test@12345",
        "role": "ADMIN",
    }

    response = client.post("/api/auth/register", json=data)

    assert response.status_code == 422