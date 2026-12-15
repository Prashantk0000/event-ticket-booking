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
from app.models.user import User
from app.schemas.event import (
    EventCreate,
    EventResponse,
    EventSearch,
    EventUpdate,
)
from app.services.event_service import (
    EventCodeAlreadyExists,
    EventNotFound,
    create_event,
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