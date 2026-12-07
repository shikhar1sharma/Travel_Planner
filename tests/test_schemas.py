"""Unit tests for the trip schemas.

These lock in the three design decisions from docs/phase1-decisions.md:
  - D1: TripRequest accepts free text plus optional constraints.
  - D2: Itinerary.total_cost_usd is derived, not supplied.
  - D3: the schema rejects shape-invalid data (types, ranges, dates).
"""

from datetime import date, time

import pytest
from pydantic import ValidationError

from src.schemas.trip import Itinerary, Segment, SegmentType, TripRequest


def _segment(**overrides) -> Segment:
    """A valid Segment with fields overridable per test."""
    base = dict(day=1, type=SegmentType.meal, title="Dinner", location="Lisbon", cost_usd=20.0)
    base.update(overrides)
    return Segment(**base)


def _itinerary(**overrides) -> Itinerary:
    """A valid Itinerary with fields overridable per test."""
    base = dict(
        destination="Lisbon",
        start_date=date(2026, 5, 1),
        end_date=date(2026, 5, 4),
        travelers=2,
        summary="Four days of food and history.",
        segments=[_segment(day=1, cost_usd=0.0), _segment(day=2, cost_usd=45.5)],
    )
    base.update(overrides)
    return Itinerary(**base)


# --- TripRequest (Decision 1) ---

def test_triprequest_minimal_is_valid():
    req = TripRequest(query="4 days in Lisbon")
    assert req.travelers == 1  # default
    assert req.destination is None  # optional, model infers later


def test_triprequest_accepts_explicit_constraints():
    req = TripRequest(query="trip", budget_usd=1200, travelers=3, email="a@b.com")
    assert req.budget_usd == 1200
    assert req.email == "a@b.com"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"query": ""},  # empty query
        {"query": "x", "email": "not-an-email"},  # bad email
        {"query": "x", "budget_usd": 0},  # budget must be > 0
        {"query": "x", "travelers": 0},  # travelers must be >= 1
        {"query": "x", "start_date": date(2026, 5, 4), "end_date": date(2026, 5, 1)},  # end < start
    ],
)
def test_triprequest_rejects_bad_input(kwargs):
    with pytest.raises(ValidationError):
        TripRequest(**kwargs)


# --- Segment (Decision 3) ---

@pytest.mark.parametrize(
    "kwargs",
    [
        {"day": 0},  # day must be >= 1
        {"cost_usd": -1},  # cost must be >= 0
        {"title": ""},  # non-empty
        {"type": "teleport"},  # not in the enum
    ],
)
def test_segment_rejects_bad_input(kwargs):
    with pytest.raises(ValidationError):
        _segment(**kwargs)


def test_segment_accepts_optional_times():
    seg = _segment(start_time=time(19, 0), end_time=time(21, 0))
    assert seg.start_time == time(19, 0)


# --- Itinerary (Decisions 2 and 3) ---

def test_itinerary_total_is_derived_from_segments():
    it = _itinerary(segments=[_segment(cost_usd=10), _segment(cost_usd=15.25)])
    assert it.total_cost_usd == 25.25


def test_itinerary_total_ignores_any_supplied_value():
    # Even if a caller tries to pass a total, the computed field wins.
    it = _itinerary(total_cost_usd=9999)  # type: ignore[call-arg]
    assert it.total_cost_usd == 45.5  # 0 + 45.5 from the default segments


def test_itinerary_rejects_end_before_start():
    with pytest.raises(ValidationError):
        _itinerary(start_date=date(2026, 5, 4), end_date=date(2026, 5, 1))


def test_itinerary_requires_at_least_one_segment():
    with pytest.raises(ValidationError):
        _itinerary(segments=[])


# --- Schema shape (Decision 2: total absent from input, present on output) ---

def test_total_absent_from_input_schema():
    props = Itinerary.model_json_schema(mode="validation")["properties"]
    assert "total_cost_usd" not in props


def test_total_present_in_output_schema():
    props = Itinerary.model_json_schema(mode="serialization")["properties"]
    assert "total_cost_usd" in props
