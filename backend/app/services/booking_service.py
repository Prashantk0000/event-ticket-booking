import secrets
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event


class EventNotFound(Exception):
    pass


class NotEnoughSeats(Exception):
    pass


class EventPast(Exception):
    pass


class BookingNotFound(Exception):
    pass


class BookingCannotBeCancelled(Exception):
    pass


def create_booking(db: Session, user_id: int, event_id: int, quantity: int) -> Booking:
    event = db.scalar(
        select(Event).where(Event.id == event_id).with_for_update()
    )
    if event is None:
        raise EventNotFound()
    now = datetime.now(event.event_date.tzinfo or ZoneInfo("UTC"))
    if event.event_date <= now:
        raise EventPast()
    if quantity > event.available_seats:
        raise NotEnoughSeats()

    event.available_seats -= quantity
    booking = Booking(
        booking_code=f"EVT-{secrets.token_hex(5).upper()}",
        user_id=user_id,
        event_id=event.id,
        quantity=quantity,
        total_price=event.ticket_price * quantity,
        status="confirmed",
    )
    db.add(booking)
    db.flush()
    db.commit()
    db.refresh(booking)
    setattr(booking, "event", event)
    return booking


def get_user_bookings(db: Session, user_id: int) -> list[Booking]:
    statement = (
        select(Booking)
        .where(Booking.user_id == user_id)
        .order_by(Booking.created_at.desc())
    )
    bookings = list(db.scalars(statement).all())
    for booking in bookings:
        setattr(booking, "event", db.get(Event, booking.event_id))
    return bookings


def cancel_booking(db: Session, user_id: int, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None or booking.user_id != user_id:
        raise BookingNotFound()
    if booking.status == "cancelled":
        raise BookingCannotBeCancelled()

    event = db.scalar(
        select(Event).where(Event.id == booking.event_id).with_for_update()
    )
    if event is not None:
        now = datetime.now(event.event_date.tzinfo or ZoneInfo("UTC"))
        if event.event_date <= now:
            raise BookingCannotBeCancelled()
    if event is not None:
        event.available_seats += booking.quantity
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    setattr(booking, "event", event)
    return booking
