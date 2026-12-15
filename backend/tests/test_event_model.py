from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError


def make_event(**overrides):
    from app.models.event import Event

    data = {
        "event_code": "TECH001",
        "name": "Tech Conference",
        "venue": "New Delhi",
        "category": "Conference",
        "event_date": datetime.now(timezone.utc) + timedelta(days=10),
        "ticket_price": Decimal("499.99"),
        "available_seats": 100,
    }

    data.update(overrides)

    return Event(**data)


def test_create_event(db_session):
    event = make_event()

    db_session.add(event)
    db_session.flush()
    db_session.refresh(event)

    assert event.id is not None
    assert event.event_code == "TECH001"
    assert event.name == "Tech Conference"
    assert event.venue == "New Delhi"
    assert event.category == "Conference"
    assert event.ticket_price == Decimal("499.99")
    assert event.available_seats == 100
    assert event.created_at is not None


def test_duplicate_event_code_not_allowed(db_session):
    first_event = make_event()

    second_event = make_event(
        name="Another Conference"
    )

    db_session.add(first_event)
    db_session.flush()

    db_session.add(second_event)

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_duplicate_event_code_on_update(db_session):
    first_event = make_event(event_code="TECH001")
    second_event = make_event(event_code="TECH002")

    db_session.add_all([first_event, second_event])
    db_session.flush()

    second_event.event_code = "TECH001"

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_negative_ticket_price_not_allowed(db_session):
    event = make_event(
        ticket_price=Decimal("-100.00")
    )

    db_session.add(event)

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_negative_seats_not_allowed(db_session):
    event = make_event(available_seats=-5)

    db_session.add(event)

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_zero_seats_allowed(db_session):
    event = make_event(available_seats=0)

    db_session.add(event)
    db_session.flush()

    assert event.available_seats == 0


def test_free_event_allowed(db_session):
    event = make_event(
        ticket_price=Decimal("0.00")
    )

    db_session.add(event)
    db_session.flush()

    assert event.ticket_price == Decimal("0.00")