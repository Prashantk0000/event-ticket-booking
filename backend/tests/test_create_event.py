from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.models.event import Event


@pytest.fixture
def event_data():
    return {
        "event_code": "MUSIC001",
        "name": "Delhi Music Festival",
        "venue": "New Delhi",
        "category": "Concert",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=10)
        ).isoformat(),
        "ticket_price": 999.99,
        "available_seats": 500,
    }


def test_admin_can_create_event(
    client, admin_headers, event_data, db_session
):
    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers,
    )

    assert response.status_code == 201

    result = response.json()

    assert result["id"] > 0
    assert result["event_code"] == "MUSIC001"
    assert result["name"] == event_data["name"]
    assert result["available_seats"] == 500
    assert Decimal(str(result["ticket_price"])) == Decimal("999.99")

    event = db_session.scalar(
        select(Event).where(Event.event_code == "MUSIC001")
    )

    assert event is not None
    assert event.available_seats == 500


def test_normal_user_cannot_create_event(
    client, user_headers, event_data
):
    response = client.post(
        "/api/events",
        json=event_data,
        headers=user_headers,
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_event(
    client, event_data
):
    response = client.post(
        "/api/events",
        json=event_data,
    )

    assert response.status_code == 401


def test_duplicate_event_code_rejected(
    client, admin_headers, event_data
):
    first_response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers,
    )

    assert first_response.status_code == 201

    event_data["name"] = "Another Music Festival"

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


def test_event_code_is_normalized(
    client, admin_headers, event_data
):
    event_data["event_code"] = "  music001  "

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "MUSIC001"


def test_duplicate_event_code_case_insensitive(
    client, admin_headers, event_data
):
    first_response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers,
    )

    assert first_response.status_code == 201

    event_data["event_code"] = "music001"

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers,
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "field,value",
    [
        ("ticket_price", -100),
        ("available_seats", -5),
        ("available_seats", 2.5),
        ("available_seats", True),
        ("name", ""),
        ("venue", "   "),
        ("category", ""),
        ("event_code", ""),
        ("ticket_price", 99.999),
    ],
)
def test_invalid_event_data(
    client, admin_headers, event_data, field, value
):
    event_data[field] = value

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers,
    )

    assert response.status_code == 422