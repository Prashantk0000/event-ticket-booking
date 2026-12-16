from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse, TicketBookingCreate
from app.models.event import Event
from app.services.booking_service import (
    BookingCannotBeCancelled,
    BookingNotFound,
    EventNotFound,
    EventPast,
    NotEnoughSeats,
    cancel_booking,
    create_booking,
    get_user_bookings,
)


router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def book_event(
    data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        if data.event_id is None:
            raise HTTPException(status_code=422, detail="event_id is required")
        return create_booking(db, current_user.id, data.event_id, data.ticket_count())
    except EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found") from None
    except EventPast:
        raise HTTPException(status_code=409, detail="Cannot book a past event") from None
    except NotEnoughSeats:
        raise HTTPException(status_code=409, detail="Not enough seats available") from None


@router.get("", response_model=list[BookingResponse])
@router.get("/me", response_model=list[BookingResponse], include_in_schema=False)
@router.get("/my-bookings", response_model=list[BookingResponse], include_in_schema=False)
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_bookings(db, current_user.id)


@router.delete("/{booking_id}", response_model=BookingResponse)
@router.post("/{booking_id}/cancel", response_model=BookingResponse, include_in_schema=False)
def cancel(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return cancel_booking(db, current_user.id, booking_id)
    except BookingNotFound:
        raise HTTPException(status_code=404, detail="Booking not found") from None
    except BookingCannotBeCancelled:
        raise HTTPException(status_code=409, detail="Booking cannot be cancelled") from None
