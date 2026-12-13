from datetime import timedelta

import jwt
import pytest

from app.token import create_access_token, decode_access_token


def test_create_access_token():
    token = create_access_token(user_id=1)

    assert isinstance(token, str)
    assert len(token) > 0


def test_decode_access_token():
    token = create_access_token(user_id=10)

    payload = decode_access_token(token)

    assert payload["sub"] == "10"
    assert "exp" in payload


def test_expired_token():
    token = create_access_token(
        user_id=1,
        expires_delta=timedelta(seconds=-10),
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_token():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid-token")