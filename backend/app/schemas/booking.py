from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BookingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: int | None = Field(default=None, gt=0)
    quantity: int | None = Field(default=None, ge=1, le=10)
    tickets: int | None = Field(default=None, ge=1, le=10)

    def ticket_count(self) -> int:
        return self.tickets if self.tickets is not None else (self.quantity or 1)


class TicketBookingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tickets: int = Field(ge=1, le=10)


class AddSeatsCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seats: int = Field(gt=0, le=2147483647)


class EventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_date: datetime
    ticket_price: Decimal


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_code: str
    event_id: int
    quantity: int
    total_price: Decimal
    status: str
    created_at: datetime
    event: EventSummary | None = None
