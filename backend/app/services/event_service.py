from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventCreate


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