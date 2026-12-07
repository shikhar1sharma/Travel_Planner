"""Tests for the planner retry loop, using a fake provider (no API calls).

The fake satisfies the Provider protocol structurally: it has a `model`
attribute and a `complete` method. It returns a scripted sequence of raw tool
inputs, so we can drive the planner through success, recovery, and failure.
"""

import pytest

from src.planner import PlanningError, plan_trip
from src.providers.base import RawCompletion
from src.schemas.trip import TripRequest


def _valid_itinerary_args() -> dict:
    """Raw tool args that pass Itinerary validation."""
    return {
        "destination": "Lisbon",
        "start_date": "2026-05-01",
        "end_date": "2026-05-04",
        "travelers": 2,
        "summary": "Food and history.",
        "segments": [
            {"day": 1, "type": "meal", "title": "Dinner", "location": "Lisbon", "cost_usd": 40},
            {"day": 2, "type": "activity", "title": "Alfama walk", "location": "Lisbon", "cost_usd": 0},
        ],
    }


def _invalid_itinerary_args() -> dict:
    """Raw tool args that FAIL validation: day=0 and a negative cost."""
    args = _valid_itinerary_args()
    args["segments"][0]["day"] = 0
    args["segments"][1]["cost_usd"] = -10
    return args


class FakeProvider:
    """Returns a scripted list of tool inputs, one per call."""

    model = "claude-haiku-4-5"

    def __init__(self, scripted_inputs: list[dict], tokens: tuple[int, int] = (100, 50)):
        self._scripted = list(scripted_inputs)
        self._tokens = tokens
        self.calls = 0

    def complete(self, system, messages, tool) -> RawCompletion:
        self.calls += 1
        tool_input = self._scripted.pop(0)
        return RawCompletion(tool_input, self._tokens[0], self._tokens[1])


REQUEST = TripRequest(query="4 days in Lisbon", budget_usd=1200, travelers=2)


def test_first_try_success():
    provider = FakeProvider([_valid_itinerary_args()])
    result = plan_trip(REQUEST, provider)

    assert result.attempts == 1
    assert provider.calls == 1
    assert result.itinerary.destination == "Lisbon"
    assert result.itinerary.total_cost_usd == 40  # derived from segments
    assert result.input_tokens == 100
    assert result.output_tokens == 50
    assert result.cost_usd == pytest.approx(100 / 1e6 * 1.0 + 50 / 1e6 * 5.0)
    assert result.model == "claude-haiku-4-5"


def test_recovers_after_one_invalid_attempt():
    provider = FakeProvider([_invalid_itinerary_args(), _valid_itinerary_args()])
    result = plan_trip(REQUEST, provider)

    assert result.attempts == 2
    assert provider.calls == 2
    # tokens accumulate across BOTH attempts (failed try is not free)
    assert result.input_tokens == 200
    assert result.output_tokens == 100


def test_raises_after_exhausting_attempts():
    provider = FakeProvider([_invalid_itinerary_args()] * 3)
    with pytest.raises(PlanningError) as exc_info:
        plan_trip(REQUEST, provider, max_attempts=3)

    assert exc_info.value.attempts == 3
    assert provider.calls == 3
    # the carried error mentions a failing field
    assert "day" in exc_info.value.last_error or "cost_usd" in exc_info.value.last_error


def test_feedback_is_sent_on_retry():
    """On the second call, the user message should include the prior errors."""
    seen_messages = []

    class RecordingProvider(FakeProvider):
        def complete(self, system, messages, tool):
            seen_messages.append(messages[0]["content"])
            return super().complete(system, messages, tool)

    provider = RecordingProvider([_invalid_itinerary_args(), _valid_itinerary_args()])
    plan_trip(REQUEST, provider)

    assert "failed validation" not in seen_messages[0]  # first attempt: clean
    assert "failed validation" in seen_messages[1]  # retry: carries the errors