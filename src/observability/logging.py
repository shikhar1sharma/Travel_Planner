"""Structured per-request logging for /plan.

One JSON line per planned trip, capturing the operational metrics the brief
asks for (tokens, cost, latency) plus enough context to debug. Deliberately
omits PII: name and email are never logged (see docs/phase1-decisions.md,
Decision 1 open item).
"""

from __future__ import annotations

import json
import logging

from src.planner import PlanResult
from src.schemas.trip import TripRequest

logger = logging.getLogger("trip.plan")


def log_plan_result(request: TripRequest, result: PlanResult, prompt_version: str) -> None:
    logger.info(
        json.dumps(
            {
                "event": "plan.success",
                "model": result.model,
                "prompt_version": prompt_version,
                "attempts": result.attempts,
                "input_tokens": result.input_tokens,
                "output_tokens": result.output_tokens,
                "cost_usd": result.cost_usd,
                "latency_ms": result.latency_ms,
                # Non-PII request context only:
                "destination": result.itinerary.destination,
                "travelers": request.travelers,
                "segments": len(result.itinerary.segments),
            }
        )
    )