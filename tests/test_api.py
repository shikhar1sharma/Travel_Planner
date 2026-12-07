"""Endpoint tests for POST /plan, with the provider overridden by a fake."""

from fastapi.testclient import TestClient

from src.api.app import app, get_provider
from src.providers.base import RawCompletion
from tests.test_planner import _invalid_itinerary_args, _valid_itinerary_args


class FakeProvider:
    model = "claude-haiku-4-5"

    def __init__(self, scripted_inputs):
        self._scripted = list(scripted_inputs)

    def complete(self, system, messages, tool) -> RawCompletion:
        return RawCompletion(self._scripted.pop(0), 100, 50)


client = TestClient(app)


def _use(provider):
    app.dependency_overrides[get_provider] = lambda: provider


def teardown_function():
    app.dependency_overrides.clear()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_plan_success():
    _use(FakeProvider([_valid_itinerary_args()]))
    resp = client.post("/plan", json={"query": "4 days in Lisbon", "budget_usd": 1200, "travelers": 2})

    assert resp.status_code == 200
    body = resp.json()
    assert body["itinerary"]["destination"] == "Lisbon"
    assert body["itinerary"]["total_cost_usd"] == 40  # derived, present in output
    assert body["meta"]["attempts"] == 1
    assert body["meta"]["prompt_version"] == "v1"
    assert body["meta"]["cost_usd"] > 0


def test_plan_returns_422_when_all_attempts_fail():
    _use(FakeProvider([_invalid_itinerary_args()] * 3))
    resp = client.post("/plan", json={"query": "4 days in Lisbon"})

    assert resp.status_code == 422
    assert resp.json()["detail"]["attempts"] == 3


def test_plan_rejects_bad_input_with_422():
    # Empty query violates TripRequest (min_length=1); FastAPI validates before planning.
    resp = client.post("/plan", json={"query": ""})
    assert resp.status_code == 422