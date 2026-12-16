from datetime import datetime, timedelta, timezone

from app.models.event import Event


def create_event(db_session, code="BOOK-001", seats=10):
    event = Event(
        event_code=code,
        name="Booking Test",
        venue="Test Arena",
        category="Music",
        event_date=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=500,
        available_seats=seats,
    )
    db_session.add(event)
    db_session.flush()
    return event


def test_book_event_decreases_seats(client, db_session, user_headers):
    event = create_event(db_session)

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 3},
        headers=user_headers,
    )

    assert response.status_code == 201
    assert response.json()["quantity"] == 3
    assert response.json()["total_price"] == "1500.00"
    assert db_session.get(Event, event.id).available_seats == 7


def test_past_event_cannot_be_booked(client, db_session, user_headers):
    event = Event(
        event_code="PAST-001",
        name="Past Event",
        venue="Old Arena",
        category="Arts",
        event_date=datetime.now(timezone.utc) - timedelta(days=1),
        ticket_price=100,
        available_seats=5,
    )
    db_session.add(event)
    db_session.flush()

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 1},
        headers=user_headers,
    )

    assert response.status_code == 409
    assert db_session.get(Event, event.id).available_seats == 5


def test_cancel_booking_restores_seats(client, db_session, user_headers):
    event = create_event(db_session)
    create_response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers=user_headers,
    )
    booking_id = create_response.json()["id"]

    cancel_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers,
    )

    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"
    assert db_session.get(Event, event.id).available_seats == 10


def test_admin_can_add_seats(client, db_session, admin_headers):
    event = create_event(db_session)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 60
