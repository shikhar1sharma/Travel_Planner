"""Tests for the eval checks and the runner (fake provider, no API calls)."""

from datetime import date, time

from evals import checks
from evals.cases import EvalCase
from evals.runner import run_evals
from src.providers.base import RawCompletion
from src.schemas.trip import Itinerary, Segment, SegmentType, TripRequest


def _itin(segments, start=date(2026, 5, 1), end=date(2026, 5, 2), destination="Lisbon") -> Itinerary:
    return Itinerary(
        destination=destination,
        start_date=start,
        end_date=end,
        travelers=2,
        summary="s",
        segments=segments,
    )


def _seg(day=1, cost=20.0, start_time=None, end_time=None, title="x") -> Segment:
    return Segment(
        day=day, type=SegmentType.activity, title=title, location="Lisbon",
        cost_usd=cost, start_time=start_time, end_time=end_time,
    )


# --- individual checks ---

def test_budget_respected_pass_and_fail():
    itin = _itin([_seg(1, 20), _seg(2, 20)])  # total 40
    assert checks.budget_respected(TripRequest(query="x", budget_usd=100), itin) is None
    assert checks.budget_respected(TripRequest(query="x", budget_usd=30), itin) is not None
    assert checks.budget_respected(TripRequest(query="x"), itin) is None  # no budget -> n/a


def test_days_within_trip_length():
    good = _itin([_seg(1), _seg(2)])
    bad = _itin([_seg(1), _seg(3)])  # trip is 2 days; day 3 is out of range
    assert checks.days_within_trip_length(TripRequest(query="x"), good) is None
    assert checks.days_within_trip_length(TripRequest(query="x"), bad) is not None


def test_all_days_covered():
    covered = _itin([_seg(1), _seg(2)])
    gap = _itin([_seg(1), _seg(1)])  # day 2 missing
    assert checks.all_days_covered(TripRequest(query="x"), covered) is None
    assert checks.all_days_covered(TripRequest(query="x"), gap) is not None


def test_no_time_overlap_within_day():
    ok = _itin([_seg(1, start_time=time(9), end_time=time(10)),
                _seg(1, start_time=time(10), end_time=time(11)), _seg(2)])
    overlap = _itin([_seg(1, start_time=time(9), end_time=time(11), title="A"),
                     _seg(1, start_time=time(10), end_time=time(12), title="B"), _seg(2)])
    assert checks.no_time_overlap_within_day(TripRequest(query="x"), ok) is None
    assert checks.no_time_overlap_within_day(TripRequest(query="x"), overlap) is not None


def test_destination_matches():
    itin = _itin([_seg(1), _seg(2)], destination="Lisbon, Portugal")
    assert checks.destination_matches(TripRequest(query="x", destination="Lisbon"), itin) is None
    assert checks.destination_matches(TripRequest(query="x", destination="Paris"), itin) is not None
    assert checks.destination_matches(TripRequest(query="x"), itin) is None  # none requested


def test_dates_match():
    itin = _itin([_seg(1), _seg(2)])
    ok = TripRequest(query="x", start_date=date(2026, 5, 1), end_date=date(2026, 5, 2))
    bad = TripRequest(query="x", start_date=date(2026, 5, 3))
    assert checks.dates_match(ok, itin) is None
    assert checks.dates_match(bad, itin) is not None


# --- runner end to end with a fake provider ---

class CannedProvider:
    model = "claude-haiku-4-5"

    def complete(self, system, messages, tool) -> RawCompletion:
        args = {
            "destination": "Lisbon",
            "start_date": "2026-05-01",
            "end_date": "2026-05-02",
            "travelers": 2,
            "summary": "s",
            "segments": [
                {"day": 1, "type": "activity", "title": "A", "location": "Lisbon", "cost_usd": 20},
                {"day": 2, "type": "meal", "title": "B", "location": "Lisbon", "cost_usd": 20},
            ],
        }
        return RawCompletion(args, 100, 50)


def test_runner_aggregates_pass_and_fail():
    passing = EvalCase("ok", TripRequest(
        query="2 days in Lisbon", destination="Lisbon",
        start_date=date(2026, 5, 1), end_date=date(2026, 5, 2), budget_usd=1000, travelers=2))
    failing = EvalCase("over-budget", TripRequest(
        query="2 days in Lisbon", destination="Lisbon",
        start_date=date(2026, 5, 1), end_date=date(2026, 5, 2), budget_usd=10, travelers=2))

    report = run_evals(CannedProvider(), cases=[passing, failing])

    assert report["total_cases"] == 2
    assert report["passed"] == 1
    assert report["failed"] == 1
    assert report["pass_rate"] == 0.5
    assert report["total_cost_usd"] > 0
    assert report["per_check"]["budget_respected"] == {"pass": 1, "fail": 1}
    assert report["latency_ms_p50"] is not None
