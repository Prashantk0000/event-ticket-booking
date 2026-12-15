from datetime import datetime, date
from pydantic import BaseModel, Field, model_validator
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Annotated
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class EventBase(BaseModel):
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

    @field_validator("event_code", mode="before")
    @classmethod
    def normalize_event_code(cls, value):
        if isinstance(value, str):
            return value.strip().upper()

        return value


class EventCreate(EventBase):
    available_seats: int = Field(
        ge=0,
        le=2147483647,
        strict=True,
    )


class EventUpdate(EventBase):
    pass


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
    
class EventSearch(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
    )

    venue: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    category: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )

    start_date: date | None = None

    end_date: date | None = Field(
        default=None,
        lt=date.max,
    )

    min_price: Decimal | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False,
    )

    max_price: Decimal | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False,
    )

    @model_validator(mode="after")
    def validate_ranges(self):

        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError(
                "Minimum price cannot exceed maximum price"
            )

        if (
            self.start_date is not None
            and self.end_date is not None
            and self.start_date > self.end_date
        ):
            raise ValueError(
                "Start date cannot be after end date"
            )

        return self