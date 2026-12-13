import pytest


@pytest.fixture
def registered_user(client):
    data = {
        "name": "Prashant Kumar",
        "email": "prashant@example.com",
        "password": "Test@12345",
    }

    response = client.post("/api/auth/register", json=data)

    assert response.status_code == 201

    return data


def test_login_success(client, registered_user):
    data = {
        "email": registered_user["email"],
        "password": registered_user["password"],
    }

    response = client.post("/api/auth/login", json=data)

    assert response.status_code == 200

    result = response.json()

    assert result["access_token"]
    assert result["token_type"] == "bearer"
    assert "password" not in result


def test_login_wrong_password(client, registered_user):
    data = {
        "email": registered_user["email"],
        "password": "WrongPassword123",
    }

    response = client.post("/api/auth/login", json=data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_unknown_email(client):
    data = {
        "email": "unknown@example.com",
        "password": "Test@12345",
    }

    response = client.post("/api/auth/login", json=data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_invalid_email(client):
    data = {
        "email": "invalid-email",
        "password": "Test@12345",
    }

    response = client.post("/api/auth/login", json=data)

    assert response.status_code == 422


def test_login_missing_password(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "prashant@example.com"},
    )

    assert response.status_code == 422