from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from app.models.event import Event


IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture
def sample_events(db_session):
    now = datetime.now(IST)

    events = [
        Event(
            event_code="MUSIC001",
            name="Delhi Music Festival",
            venue="New Delhi",
            category="Concert",
            event_date=now + timedelta(days=5),
            ticket_price=Decimal("500.00"),
            available_seats=100,
        ),
        Event(
            event_code="TECH001",
            name="Python Developer Conference",
            venue="Noida",
            category="Conference",
            event_date=now + timedelta(days=10),
            ticket_price=Decimal("1500.00"),
            available_seats=200,
        ),
        Event(
            event_code="SPORT001",
            name="Cricket Championship",
            venue="New Delhi",
            category="Sports",
            event_date=now + timedelta(days=15),
            ticket_price=Decimal("1000.00"),
            available_seats=50,
        ),
        Event(
            event_code="PAST001",
            name="Old Music Festival",
            venue="New Delhi",
            category="Concert",
            event_date=now - timedelta(days=5),
            ticket_price=Decimal("300.00"),
            available_seats=20,
        ),
    ]

    db_session.add_all(events)
    db_session.flush()

    return events


def test_search_by_name(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events/search",
        params={"name": "music"},
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 1
    assert events[0]["event_code"] == "MUSIC001"


def test_search_by_venue(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events/search",
        params={"venue": "delhi"},
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 2


def test_search_by_category(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events/search",
        params={"category": "conference"},
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 1
    assert events[0]["event_code"] == "TECH001"


def test_search_by_price_range(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events/search",
        params={
            "min_price": 500,
            "max_price": 1000,
        },
        headers=user_headers,
    )

    assert response.status_code == 200

    codes = [
        event["event_code"]
        for event in response.json()
    ]

    assert codes == ["MUSIC001", "SPORT001"]


def test_search_by_date_range(
    client, user_headers, sample_events
):
    today = datetime.now(IST).date()

    response = client.get(
        "/api/events/search",
        params={
            "start_date": (
                today + timedelta(days=4)
            ).isoformat(),
            "end_date": (
                today + timedelta(days=6)
            ).isoformat(),
        },
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 1
    assert events[0]["event_code"] == "MUSIC001"


def test_search_with_multiple_filters(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events/search",
        params={
            "venue": "Delhi",
            "category": "Concert",
            "max_price": 600,
        },
        headers=user_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 1
    assert events[0]["event_code"] == "MUSIC001"


def test_search_excludes_past_events(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events/search",
        headers=user_headers,
    )

    assert response.status_code == 200

    codes = [
        event["event_code"]
        for event in response.json()
    ]

    assert codes == [
        "MUSIC001",
        "TECH001",
        "SPORT001",
    ]


def test_search_no_matching_events(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events/search",
        params={"name": "NonExistingEvent"},
        headers=user_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    "params",
    [
        {"min_price": -100},
        {"max_price": -10},
        {"min_price": 1000, "max_price": 500},
        {
            "start_date": "2027-12-31",
            "end_date": "2027-01-01",
        },
        {"start_date": "invalid-date"},
    ],
)
def test_invalid_search_filters(
    client, user_headers, params
):
    response = client.get(
        "/api/events/search",
        params=params,
        headers=user_headers,
    )

    assert response.status_code == 422


def test_search_requires_authentication(client):
    response = client.get("/api/events/search")

    assert response.status_code == 401