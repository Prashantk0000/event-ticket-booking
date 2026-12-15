from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventCreate, EventSearch
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo


class EventCodeAlreadyExists(Exception):
    pass


def create_event(
    db: Session,
    data: EventCreate,
) -> Event:

    statement = (
        insert(Event)
        .values(**data.model_dump())
        .on_conflict_do_nothing(
            index_elements=[Event.event_code]
        )
        .returning(Event)
    )

    event = db.scalar(statement)

    if event is None:
        db.rollback()
        raise EventCodeAlreadyExists()

    db.commit()
    db.refresh(event)

    return event

def get_upcoming_events(db: Session) -> list[Event]:
    statement = (
        select(Event)
        .where(Event.event_date > func.now())
        .order_by(
            Event.event_date.asc(),
            Event.id.asc(),
        )
    )

    return list(db.scalars(statement).all())

IST = ZoneInfo("Asia/Kolkata")


def search_events(
    db: Session,
    filters: EventSearch,
) -> list[Event]:

    statement = select(Event).where(
        Event.event_date > func.now()
    )

    if filters.name:
        statement = statement.where(
            Event.name.icontains(
                filters.name,
                autoescape=True,
            )
        )

    if filters.venue:
        statement = statement.where(
            Event.venue.icontains(
                filters.venue,
                autoescape=True,
            )
        )

    if filters.category:
        statement = statement.where(
            func.lower(Event.category)
            == filters.category.lower()
        )

    if filters.min_price is not None:
        statement = statement.where(
            Event.ticket_price >= filters.min_price
        )

    if filters.max_price is not None:
        statement = statement.where(
            Event.ticket_price <= filters.max_price
        )

    if filters.start_date:
        start = datetime.combine(
            filters.start_date,
            time.min,
            tzinfo=IST,
        )

        statement = statement.where(
            Event.event_date >= start
        )

    if filters.end_date:
        end = datetime.combine(
            filters.end_date + timedelta(days=1),
            time.min,
            tzinfo=IST,
        )

        statement = statement.where(
            Event.event_date < end
        )

    statement = statement.order_by(
        Event.event_date.asc(),
        Event.id.asc(),
    )

    return list(db.scalars(statement).all())