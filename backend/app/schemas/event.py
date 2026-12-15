from datetime import datetime
from decimal import Decimal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class EventCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    event_code: str = Field(
        min_length=1,
        max_length=30,
    )

    name: str = Field(
        min_length=1,
        max_length=150,
    )

    venue: str = Field(
        min_length=1,
        max_length=200,
    )

    category: str = Field(
        min_length=1,
        max_length=50,
    )

    event_date: AwareDatetime

    ticket_price: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2,
        allow_inf_nan=False,
    )

    available_seats: int = Field(
        ge=0,
        le=2147483647,
        strict=True,
    )

    @field_validator("event_code", mode="before")
    @classmethod
    def normalize_event_code(cls, value):
        if isinstance(value, str):
            return value.strip().upper()

        return value


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_date: datetime
    ticket_price: Decimal
    available_seats: int