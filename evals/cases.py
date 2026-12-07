"""Eval cases for Phase 1.

An EvalCase is a TripRequest plus the checks that apply to it. By default a case
runs ALL_CHECKS; override `checks` for a case where some check does not apply.

GOAL: grow CASES to 15-20 varied cases. Aim for a spread across:
  - durations: 1 day, a weekend, a week
  - budgets: generous, tight, none given
  - explicitness: full constraints vs. free text only (model must infer)
  - destinations: cities, regions, different continents
  - edge cases: very tight budget, single day, large traveler count

A few seed cases are below as templates. Add yours following the same shape.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Callable

from evals.checks import ALL_CHECKS
from src.schemas.trip import Itinerary, TripRequest

Check = Callable[[TripRequest, Itinerary], "str | None"]


@dataclass(frozen=True)
class EvalCase:
    id: str
    request: TripRequest
    checks: list[Check] = field(default_factory=lambda: list(ALL_CHECKS))


CASES: list[EvalCase] = [
    # --- fully structured, with budgets ---
    EvalCase(
        id="lisbon-4d-budget",
        request=TripRequest(
            query="4 days in Lisbon focused on food and history",
            destination="Lisbon",
            start_date=date(2026, 5, 1),
            end_date=date(2026, 5, 4),
            budget_usd=1200,
            travelers=2,
        ),
    ),
    EvalCase(
        id="nyc-week-generous",
        request=TripRequest(
            query="A week in New York City, Broadway, museums and good food",
            destination="New York City",
            start_date=date(2026, 9, 7),
            end_date=date(2026, 9, 13),
            budget_usd=5000,
            travelers=2,
        ),
    ),
    EvalCase(
        id="london-weekend-structured",
        request=TripRequest(
            query="Weekend in London, history and theatre",
            destination="London",
            start_date=date(2026, 3, 21),
            end_date=date(2026, 3, 22),
            budget_usd=1100,
            travelers=2,
        ),
    ),
    EvalCase(
        id="cape-town-5d-budget",
        request=TripRequest(
            query="5 days in Cape Town, Table Mountain, wine and beaches",
            destination="Cape Town",
            start_date=date(2026, 11, 2),
            end_date=date(2026, 11, 6),
            budget_usd=2200,
            travelers=2,
        ),
    ),
    EvalCase(
        id="amsterdam-1day-structured",
        request=TripRequest(
            query="One full day in Amsterdam, canals and the main museums",
            destination="Amsterdam",
            start_date=date(2026, 4, 18),
            end_date=date(2026, 4, 18),
            budget_usd=400,
            travelers=2,
        ),
    ),

    # --- tight budgets (stress budget_respected) ---
    EvalCase(
        id="rome-1day-tight-budget",
        request=TripRequest(
            query="One day in Rome, see the main sights cheaply",
            destination="Rome",
            start_date=date(2026, 6, 10),
            end_date=date(2026, 6, 10),
            budget_usd=150,
            travelers=1,
        ),
    ),
    EvalCase(
        id="bangkok-long-weekend-tight",
        request=TripRequest(
            query="Long weekend in Bangkok on a shoestring, street food and temples",
            destination="Bangkok",
            start_date=date(2026, 1, 16),
            end_date=date(2026, 1, 18),
            budget_usd=300,
            travelers=1,
        ),
    ),
    EvalCase(
        id="mexico-city-3d-tight",
        request=TripRequest(
            query="3 days in Mexico City, tacos, museums, keep it cheap",
            destination="Mexico City",
            start_date=date(2026, 2, 6),
            end_date=date(2026, 2, 8),
            budget_usd=450,
            travelers=2,
        ),
    ),

    # --- larger traveler counts ---
    EvalCase(
        id="kyoto-5d-family",
        request=TripRequest(
            query="5 days in Kyoto with my family, temples and gardens, relaxed pace",
            destination="Kyoto",
            start_date=date(2026, 10, 12),
            end_date=date(2026, 10, 16),
            budget_usd=4000,
            travelers=4,
        ),
    ),
    EvalCase(
        id="orlando-4d-group",
        request=TripRequest(
            query="4 days in Orlando for a group of 6, theme parks",
            destination="Orlando",
            start_date=date(2026, 7, 20),
            end_date=date(2026, 7, 23),
            budget_usd=6000,
            travelers=6,
        ),
    ),

    # --- regions, not single cities ---
    EvalCase(
        id="iceland-ring-road-week",
        request=TripRequest(
            query="A week driving the Iceland ring road, waterfalls and hot springs",
            destination="Iceland",
            start_date=date(2026, 8, 1),
            end_date=date(2026, 8, 7),
            budget_usd=3500,
            travelers=2,
        ),
    ),
    EvalCase(
        id="swiss-alps-week-generous",
        request=TripRequest(
            query="A week in the Swiss Alps, hiking and scenic trains",
            destination="Switzerland",
            start_date=date(2026, 7, 4),
            end_date=date(2026, 7, 10),
            budget_usd=5500,
            travelers=2,
        ),
    ),

    # --- free text only: model must infer destination/dates/budget ---
    EvalCase(
        id="tokyo-weekend-freeform",
        request=TripRequest(
            query="A weekend in Tokyo for two, we love ramen and museums, budget about 900 dollars",
        ),
    ),
    EvalCase(
        id="paris-3d-freeform",
        request=TripRequest(
            query="Three days in Paris next spring for a couple, art and cafes, around 1500 dollars total",
        ),
    ),
    EvalCase(
        id="barcelona-5d-nobudget",
        request=TripRequest(
            query="Five days in Barcelona, Gaudi architecture, beaches and tapas",
        ),
    ),
    EvalCase(
        id="marrakech-4d-freeform",
        request=TripRequest(
            query="Four days in Marrakech, souks, gardens and a day trip to the mountains",
        ),
    ),
    EvalCase(
        id="singapore-weekend-freeform",
        request=TripRequest(
            query="A weekend stopover in Singapore, hawker food and the gardens, two travelers",
        ),
    ),
]
