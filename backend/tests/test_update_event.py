from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.models.event import Event


@pytest.fixture
def existing_event(db_session):
    event = Event(
        event_code="TECH001",
        name="Tech Conference",
        venue="New Delhi",
        category="Conference",
        event_date=(
            datetime.now(timezone.utc)
            + timedelta(days=10)
        ),
        ticket_price=Decimal("499.00"),
        available_seats=100,
    )

    db_session.add(event)
    db_session.flush()

    return event


@pytest.fixture
def update_data():
    return {
        "event_code": "TECH001",
        "name": "International Tech Conference",
        "venue": "Noida",
        "category": "Conference",
        "event_date": (
            datetime.now(timezone.utc)
            + timedelta(days=15)
        ).isoformat(),
        "ticket_price": 699.00,
    }


def test_admin_can_update_event(
    client,
    admin_headers,
    existing_event,
    update_data,
    db_session,
):
    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
        headers=admin_headers,
    )

    assert response.status_code == 200

    result = response.json()

    assert result["name"] == update_data["name"]
    assert result["venue"] == "Noida"
    assert Decimal(str(result["ticket_price"])) == Decimal("699.00")
    assert result["available_seats"] == 100

    db_session.refresh(existing_event)

    assert existing_event.name == update_data["name"]
    assert existing_event.ticket_price == Decimal("699.00")


def test_event_can_keep_its_original_code(
    client,
    admin_headers,
    existing_event,
    update_data,
):
    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["event_code"] == "TECH001"


def test_event_code_can_be_changed(
    client,
    admin_headers,
    existing_event,
    update_data,
):
    update_data["event_code"] = "tech002"

    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["event_code"] == "TECH002"


def test_duplicate_event_code_rejected_on_update(
    client,
    admin_headers,
    existing_event,
    update_data,
    db_session,
):
    another_event = Event(
        event_code="MUSIC001",
        name="Music Festival",
        venue="Delhi",
        category="Concert",
        event_date=(
            datetime.now(timezone.utc)
            + timedelta(days=20)
        ),
        ticket_price=Decimal("999.00"),
        available_seats=200,
    )

    db_session.add(another_event)
    db_session.flush()

    update_data["event_code"] = "music001"

    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"

    db_session.expire_all()

    saved_event = db_session.get(Event, existing_event.id)

    assert saved_event.event_code == "TECH001"
    assert saved_event.name == "Tech Conference"
    assert saved_event.ticket_price == Decimal("499.00")
    assert saved_event.available_seats == 100


def test_normal_user_cannot_update_event(
    client,
    user_headers,
    existing_event,
    update_data,
):
    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
        headers=user_headers,
    )

    assert response.status_code == 403


def test_update_requires_authentication(
    client,
    existing_event,
    update_data,
):
    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
    )

    assert response.status_code == 401


def test_update_nonexistent_event(
    client,
    admin_headers,
    update_data,
):
    response = client.put(
        "/api/events/999999",
        json=update_data,
        headers=admin_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_update_cannot_change_available_seats(
    client,
    admin_headers,
    existing_event,
    update_data,
    db_session,
):
    update_data["available_seats"] = 999

    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
        headers=admin_headers,
    )

    assert response.status_code == 422

    db_session.refresh(existing_event)

    assert existing_event.available_seats == 100


@pytest.mark.parametrize(
    "field,value",
    [
        ("ticket_price", -100),
        ("ticket_price", 99.999),
        ("name", ""),
        ("venue", "   "),
        ("category", ""),
        ("event_code", ""),
        ("event_date", "invalid-date"),
    ],
)
def test_invalid_event_update(
    client,
    admin_headers,
    existing_event,
    update_data,
    field,
    value,
):
    update_data[field] = value

    response = client.put(
        f"/api/events/{existing_event.id}",
        json=update_data,
        headers=admin_headers,
    )

    assert response.status_code == 422