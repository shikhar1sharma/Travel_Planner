"""Planner: orchestrates provider calls, validation, retries and metrics.

This is provider-agnostic. It asks a Provider for raw tool arguments, validates
them through the Itinerary schema, and on failure retries with the errors fed
back (Decision 5), up to max_attempts. It returns the validated itinerary plus
cost/latency/attempt metrics, or raises PlanningError if every attempt fails.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from pydantic import ValidationError

from src.observability.cost import estimate_cost_usd
from src.prompts.plan import ITINERARY_TOOL, SYSTEM_PROMPT, build_user_message
from src.providers.base import Provider
from src.schemas.trip import Itinerary, TripRequest


@dataclass(frozen=True)
class PlanResult:
    """A successful plan plus everything we log per request."""

    itinerary: Itinerary
    attempts: int
    input_tokens: int
    output_tokens: int
    cost_usd: float
    latency_ms: float
    model: str


class PlanningError(RuntimeError):
    """All attempts failed validation. Carries the last error for the 422."""

    def __init__(self, attempts: int, last_error: str) -> None:
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(f"Planning failed after {attempts} attempts: {last_error}")


def _format_errors(exc: ValidationError) -> str:
    """Turn a Pydantic ValidationError into a short, model-readable list."""
    return "\n".join(
        f"- {'.'.join(str(p) for p in err['loc'])}: {err['msg']}"
        for err in exc.errors()
    )


def plan_trip(
    request: TripRequest,
    provider: Provider,
    max_attempts: int = 3,
) -> PlanResult:
    """Produce a validated Itinerary for the request, retrying on invalid output.

    Steps for you to implement:
      1. Start a latency timer (time.perf_counter()) and running token totals.
      2. Loop attempt = 1..max_attempts:
           a. Build the user message with build_user_message(request, previous_errors).
              (previous_errors is None on the first attempt.)
           b. Call provider.complete(SYSTEM_PROMPT, [{"role": "user", "content": msg}],
              ITINERARY_TOOL) to get a RawCompletion.
           c. Add its input_tokens / output_tokens to your running totals.
           d. Try Itinerary.model_validate(raw.tool_input).
                - On success: return a PlanResult with attempts=attempt,
                  the token totals, cost from estimate_cost_usd(provider.model, ...),
                  latency in ms, and provider.model.
                - On ValidationError: set previous_errors = _format_errors(exc)
                  and continue the loop.
      3. If the loop finishes without success, raise PlanningError(max_attempts,
         previous_errors).
    """
    started = time.perf_counter()
    input_tokens = output_tokens = 0
    previous_errors: str | None = None

    for attempt in range(1, max_attempts + 1):
        message = build_user_message(request, previous_errors)
        raw = provider.complete(
            SYSTEM_PROMPT,
            [{"role": "user", "content": message}],
            ITINERARY_TOOL,
        )
        input_tokens += raw.input_tokens
        output_tokens += raw.output_tokens

        try:
            itinerary = Itinerary.model_validate(raw.tool_input)
        except ValidationError as exc:
            previous_errors = _format_errors(exc)
            continue

        return PlanResult(
            itinerary=itinerary,
            attempts=attempt,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=estimate_cost_usd(provider.model, input_tokens, output_tokens),
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
            model=provider.model,
        )

    raise PlanningError(max_attempts, previous_errors or "no error recorded")
