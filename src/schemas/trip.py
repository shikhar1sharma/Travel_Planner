"""Pydantic schemas for the trip planner.

This file is the input/output contract for `POST /plan` and carries three
design decisions (see docs/phase1-decisions.md):
  - Decision 1: TripRequest is free text plus optional explicit constraints.
  - Decision 2: the itinerary total is DERIVED from segments, never supplied.
  - Decision 3: the schema enforces shape invariants; evals check feasibility.
"""

from __future__ import annotations

from datetime import date, time
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, computed_field, model_validator


class SegmentType(str, Enum):
    """Allowed kinds of itinerary segment. A str-enum serializes to plain
    strings and constrains the model to this fixed set in the tool schema."""

    flight = "flight"
    lodging = "lodging"
    activity = "activity"
    meal = "meal"
    transport = "transport"


class Segment(BaseModel):
    """One line of the itinerary."""

    day: int = Field(ge=1, description="1-indexed day of the trip")
    type: SegmentType
    title: str = Field(min_length=1)
    location: str = Field(min_length=1)
    start_time: time | None = None
    end_time: time | None = None
    cost_usd: float = Field(ge=0, description="cost of this segment in USD")
    notes: str | None = None


class Itinerary(BaseModel):
    """The validated output contract returned by POST /plan."""

    destination: str = Field(min_length=1)
    start_date: date
    end_date: date
    travelers: int = Field(ge=1)
    currency: str = "USD"
    segments: list[Segment] = Field(min_length=1)
    summary: str

    @model_validator(mode="after")
    def _check_dates(self) -> "Itinerary":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total_cost_usd(self) -> float:
        """Derived, never supplied: a wrong total is unrepresentable."""
        return round(sum(s.cost_usd for s in self.segments), 2)


class TripRequest(BaseModel):
    """The input contract: free text plus optional explicit constraints."""

    query: str = Field(min_length=1, description="free-text trip description")
    name: str | None = None
    email: EmailStr | None = None
    destination: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    budget_usd: float | None = Field(default=None, gt=0)
    travelers: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def _check_dates(self) -> "TripRequest":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self