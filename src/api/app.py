"""FastAPI app exposing POST /plan.

Thin transport layer: validate input as TripRequest, run the planner, map the
result (or its errors) to HTTP. The provider is injected via a dependency so
tests can swap in a fake with no API calls.
"""

from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from src.config import settings
from src.planner import PlanningError, PlanResult, plan_trip
from src.prompts.plan import PROMPT_VERSION
from src.providers.base import Provider, ProviderError
from src.providers.claude import ClaudeProvider
from src.observability.logging import log_plan_result
from src.schemas.trip import Itinerary, TripRequest

app = FastAPI(title="Trip Planner", version="0.1.0")


class PlanMeta(BaseModel):
    """Operational metadata returned alongside the itinerary."""

    attempts: int
    input_tokens: int
    output_tokens: int
    cost_usd: float
    latency_ms: float
    model: str
    prompt_version: str


class PlanResponse(BaseModel):
    itinerary: Itinerary
    meta: PlanMeta


def get_provider() -> Provider:
    """Production provider. Tests override this via app.dependency_overrides."""
    return ClaudeProvider(model=settings.model)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/plan", response_model=PlanResponse)
def plan(request: TripRequest, provider: Provider = Depends(get_provider)) -> PlanResponse:
    try:
        result: PlanResult = plan_trip(request, provider, max_attempts=settings.max_attempts)
    except PlanningError as exc:
        # The model could not satisfy the schema within the retry budget.
        raise HTTPException(
            status_code=422,
            detail={"attempts": exc.attempts, "error": exc.last_error},
        )
    except ProviderError as exc:
        # The backend misbehaved (no tool call, upstream error).
        raise HTTPException(status_code=502, detail=str(exc))

    log_plan_result(request, result, PROMPT_VERSION)

    return PlanResponse(
        itinerary=result.itinerary,
        meta=PlanMeta(
            attempts=result.attempts,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            cost_usd=result.cost_usd,
            latency_ms=result.latency_ms,
            model=result.model,
            prompt_version=PROMPT_VERSION,
        ),
    )