from typing import Annotated
from fastapi import Query
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import (
    get_current_user,
    require_admin,
)
from app.models.event import Event
from app.models.user import User
from app.schemas.event import (
    EventCreate,
    EventResponse,
    EventSearch,
    EventUpdate,
)
from app.schemas.booking import AddSeatsCreate, TicketBookingCreate
from app.schemas.booking import BookingResponse
from app.services.booking_service import (
    EventNotFound as BookingEventNotFound,
    EventPast,
    NotEnoughSeats,
    create_booking,
)
from app.services.event_service import (
    EventCodeAlreadyExists,
    EventNotFound,
    add_event_seats,
    create_event,
    delete_event,
    get_upcoming_events,
    search_events,
    update_event,
)


router = APIRouter(
    prefix="/api/events",
    tags=["Events"],
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    try:
        return create_event(db, data)

    except EventCodeAlreadyExists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        ) from None


@router.get(
    "",
    response_model=list[EventResponse],
)
def list_events(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_upcoming_events(db)

@router.get(
    "/search",
    response_model=list[EventResponse],
)
def search_available_events(
    filters: Annotated[EventSearch, Query()],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return search_events(db, filters)

@router.get(
    "/{event_id}",
    response_model=EventResponse,
)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return event

@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: int,
    data: TicketBookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_booking(db, current_user.id, event_id, data.tickets)
    except BookingEventNotFound:
        raise HTTPException(status_code=404, detail="Event not found") from None
    except EventPast:
        raise HTTPException(status_code=409, detail="Cannot book a past event") from None
    except NotEnoughSeats:
        raise HTTPException(status_code=409, detail="Not enough seats available") from None

@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
)
def add_seats(
    event_id: int,
    data: AddSeatsCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    try:
        return add_event_seats(db, event_id, data.seats)
    except EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found") from None

@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    try:
        delete_event(db, event_id)
    except EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found") from None

@router.put(
    "/{event_id}",
    response_model=EventResponse,
)
def edit_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    try:
        return update_event(db, event_id, data)

    except EventNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        ) from None

    except EventCodeAlreadyExists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event code already exists",
        ) from None