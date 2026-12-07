"""Prompt and tool definition for the /plan endpoint.

NOTE: SYSTEM_PROMPT here is a PLACEHOLDER. Rewriting it is the next task
(prompt engineering). The tool spec and build_user_message are the stable
plumbing the planner relies on.

Retry design (Decision 5): each attempt is an INDEPENDENT call. On a retry we
fold the previous validation errors into a fresh user message rather than
growing a conversation. This keeps providers stateless and provider-agnostic
(no dangling tool_use/tool_result bookkeeping), so the same loop works for a
local model later.
"""

from __future__ import annotations

from src.providers.base import ToolSpec
from src.schemas.trip import Itinerary, TripRequest

# Bump this whenever SYSTEM_PROMPT changes, so an eval run can be tied to the
# exact prompt that produced it.
PROMPT_VERSION = "v1"

SYSTEM_PROMPT = """\
You are a trip planner. Given a traveler's request, call the emit_itinerary tool \
with a concrete, day-by-day itinerary.

Rules:
- Budget: the sum of every segment's cost_usd must not exceed the traveler's \
stated budget. If no budget is given, keep costs reasonable.
- Days: number days starting from 1, and keep every day within the trip length. \
Include segments for each day of the trip; do not leave days empty.
- Realism: use real places for the destination and plausible USD costs for each \
segment. Do not overpack a single day.
- Missing details: if the destination, dates, or traveler count are not stated \
explicitly, infer sensible values from the request.
- Summary: keep the summary to one or two sentences.

Respect any destination, dates, traveler count, and budget the traveler states \
explicitly; those override anything you would otherwise infer."""

# The tool whose schema IS our Itinerary. mode="validation" excludes the
# computed total_cost_usd, so the model is never asked to supply it.
ITINERARY_TOOL = ToolSpec(
    name="emit_itinerary",
    description="Return the planned trip as a structured, day-by-day itinerary.",
    input_schema=Itinerary.model_json_schema(mode="validation"),
)


def build_user_message(request: TripRequest, previous_errors: str | None = None) -> str:
    """Render the trip request as the user turn. On a retry, previous_errors is
    appended so the model can correct the specific validation failures."""
    lines = [f"Trip request: {request.query}"]
    if request.destination:
        lines.append(f"Destination: {request.destination}")
    if request.start_date and request.end_date:
        lines.append(f"Dates: {request.start_date} to {request.end_date}")
    if request.budget_usd is not None:
        lines.append(f"Budget (USD): {request.budget_usd}")
    lines.append(f"Travelers: {request.travelers}")

    if previous_errors:
        lines.append(
            "\nYour previous output failed validation with these errors:\n"
            f"{previous_errors}\n"
            "Return a corrected itinerary that fixes every error."
        )
    return "\n".join(lines)
