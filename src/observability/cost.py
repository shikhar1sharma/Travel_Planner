"""Token cost accounting.

Pricing is USD per 1,000,000 tokens (input, output). Source: Claude pricing
for Haiku 4.5 ($1.00 input / $5.00 output per 1M). Keep this table in one place
so the planner never hardcodes dollar math.
"""

from __future__ import annotations

# model id -> (input $/1M, output $/1M)
PRICING: dict[str, tuple[float, float]] = {
    "claude-haiku-4-5": (1.00, 5.00),
    "claude-haiku-4-5-20251001": (1.00, 5.00),
}


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Dollar cost for a request. Unknown models cost 0.0 (e.g. a local model),
    which is correct: there is no per-token charge to report."""
    input_rate, output_rate = PRICING.get(model, (0.0, 0.0))
    cost = input_tokens / 1_000_000 * input_rate + output_tokens / 1_000_000 * output_rate
    return round(cost, 6)
