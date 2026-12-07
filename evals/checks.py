"""Code-based constraint checks for a planned itinerary.

Each check is a function (request, itinerary) -> str | None:
  - return None  -> the check passed
  - return a str -> the check failed; the string is the human-readable reason

These are pure code with no LLM judgment, so a model cannot "talk its way" past
them. They cover the feasibility constraints the schema intentionally does not
enforce (see docs/phase1-decisions.md, Decision 3).
"""

from __future__ import annotations

from collections import defaultdict

from src.schemas.trip import Itinerary, TripRequest


def _trip_length_days(itin: Itinerary) -> int:
    return (itin.end_date - itin.start_date).days + 1


def budget_respected(request: TripRequest, itin: Itinerary) -> str | None:
    if request.budget_usd is None:
        return None
    if itin.total_cost_usd > request.budget_usd:
        return f"total {itin.total_cost_usd} exceeds budget {request.budget_usd}"
    return None


def days_within_trip_length(request: TripRequest, itin: Itinerary) -> str | None:
    length = _trip_length_days(itin)
    out_of_range = sorted({s.day for s in itin.segments if s.day < 1 or s.day > length})
    if out_of_range:
        return f"segments on days {out_of_range} outside trip length {length}"
    return None


def all_days_covered(request: TripRequest, itin: Itinerary) -> str | None:
    length = _trip_length_days(itin)
    covered = {s.day for s in itin.segments}
    missing = [d for d in range(1, length + 1) if d not in covered]
    if missing:
        return f"days with no segments: {missing}"
    return None


def no_time_overlap_within_day(request: TripRequest, itin: Itinerary) -> str | None:
    by_day: dict[int, list[tuple]] = defaultdict(list)
    for s in itin.segments:
        if s.start_time is not None and s.end_time is not None:
            by_day[s.day].append((s.start_time, s.end_time, s.title))
    for day, slots in by_day.items():
        slots.sort()
        for (_s1, e1, t1), (s2, _e2, t2) in zip(slots, slots[1:]):
            if s2 < e1:
                return f"day {day}: '{t1}' and '{t2}' overlap in time"
    return None


def destination_matches(request: TripRequest, itin: Itinerary) -> str | None:
    if not request.destination:
        return None
    if request.destination.lower() not in itin.destination.lower():
        return f"itinerary destination '{itin.destination}' does not match requested '{request.destination}'"
    return None


def dates_match(request: TripRequest, itin: Itinerary) -> str | None:
    if request.start_date and itin.start_date != request.start_date:
        return f"start_date {itin.start_date} != requested {request.start_date}"
    if request.end_date and itin.end_date != request.end_date:
        return f"end_date {itin.end_date} != requested {request.end_date}"
    return None


# Default check set applied to every case unless a case overrides it.
ALL_CHECKS = [
    budget_respected,
    days_within_trip_length,
    all_days_covered,
    no_time_overlap_within_day,
    destination_matches,
    dates_match,
]
