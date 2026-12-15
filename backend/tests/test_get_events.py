from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.models.event import Event


@pytest.fixture
def create_event(db_session):

    def _create_event(code, days, seats=100):
        event = Event(
            event_code=code,
            name=f"Event {code}",
            venue="New Delhi",
            category="Concert",
            event_date=(
                datetime.now(timezone.utc)
                + timedelta(days=days)
            ),
            ticket_price=Decimal("499.00"),
            available_seats=seats,
        )

        db_session.add(event)
        db_session.flush()

        return event

    return _create_event


def test_user_can_view_upcoming_events(
    client, user_headers, create_event
):
    create_event("EVT001", 5)
    create_event("EVT002", 10)

    response = client.get(
        "/api/events",
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 2
    assert events[0]["event_code"] == "EVT001"
    assert events[1]["event_code"] == "EVT002"


def test_admin_can_view_events(
    client, admin_headers, create_event
):
    create_event("EVT001", 5)

    response = client.get(
        "/api/events",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_past_events_are_excluded(
    client, user_headers, create_event
):
    create_event("PAST001", -5)
    create_event("FUTURE001", 5)

    response = client.get(
        "/api/events",
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 1
    assert events[0]["event_code"] == "FUTURE001"


def test_events_are_sorted_by_date(
    client, user_headers, create_event
):
    create_event("LATE001", 20)
    create_event("EARLY001", 2)
    create_event("MIDDLE001", 10)

    response = client.get(
        "/api/events",
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    codes = [event["event_code"] for event in events]

    assert codes == [
        "EARLY001",
        "MIDDLE001",
        "LATE001",
    ]


def test_sold_out_event_is_visible(
    client, user_headers, create_event
):
    create_event("SOLD001", 5, seats=0)

    response = client.get(
        "/api/events",
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 1
    assert events[0]["available_seats"] == 0


def test_empty_event_list(client, user_headers):
    response = client.get(
        "/api/events",
        headers=user_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_unauthenticated_user_cannot_view_events(client):
    response = client.get("/api/events")

    assert response.status_code == 401