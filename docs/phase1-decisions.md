# Phase 1 Decisions

A running log of the design decisions for Phase 1 (`POST /plan`: free text in, validated `Itinerary` out).
For each decision: my recommendation and trade-off, then your own reasoning and the final call.
This file stays in the repo so we can revisit the "why" later and so it doubles as interview prep.

Status legend: PROPOSED (waiting on you) / ACCEPTED / CHANGED (you overrode) / REVISITED (changed later, see note).

---

## Decision 1 — What goes in `TripRequest`?

**Recommendation:** Free text plus optional explicit constraints.

```text
query: str                       # required, the free-text ask
destination: str | None          # optional explicit overrides
start_date / end_date: date | None
budget_usd: float | None
travelers: int = 1
```

If an explicit field is given it is authoritative; otherwise the model infers it from `query`.

**Trade-off:** Evals need ground-truth constraints (e.g. budget) to check feasibility. If budget only lives inside free text, the eval has to re-parse it, which is fragile. Cost: larger input surface and a precedence rule (explicit wins over text).

**Interview line:** "I separate user-stated constraints from model-inferred ones, so my evals have ground truth."

**My thinking:**
> Even, I am thinking of the same fields. I added Name and email to distinguish based on the traveller id.

Follow-up: `name` identifies the requester; `email` uses Pydantic `EmailStr` for format validation (adds the `email-validator` dependency). `travelers` stays a headcount, not an identity. Both `name` and `email` are PII, so the observability layer must redact them in logs (see Open questions).

**Final call:** CHANGED

---

## Decision 2 — Cost honesty in `Itinerary`

**Recommendation:** Recompute `total_cost_usd` from the segments in code via a `model_validator(mode="after")`. Never trust the model's own total.

**Trade-off:** LLMs are unreliable at arithmetic and aggregation, so recomputing guarantees an internally consistent total the budget eval can trust. Cost: if the model omits a segment's cost the total is still wrong, but that is caught separately by requiring `cost_usd >= 0` per segment.

**Interview line:** "I never trust an LLM for arithmetic. Aggregation happens deterministically in code."

**My thinking:**
> _(write here)_

**Final call:** ACCEPTED

---

## Decision 3 — What validates in the schema vs in the evals

**Recommendation:** Schema enforces invariants that must always hold for the object to be coherent; evals check feasibility that depends on the request.

- **Schema:** types, `end_date >= start_date`, `travelers >= 1`, `budget_usd > 0`, `cost_usd >= 0`, `total = sum(segments)`.
- **Evals:** budget respected given this budget, every segment's day within trip length, no overlapping time slots on a day, destination matches the request.

Rule of thumb: checkable from the object alone and always true -> schema. Needs request context or is a quality judgment -> eval.

**Interview line:** "Schema guarantees shape; evals guarantee feasibility. Different failure modes, different tools."

**My thinking:**
> _(write here)_

**Final call:** ACCEPTED

---

## Decision 4 — Structured output mechanism

**Recommendation:** Forced tool use on Claude. Generate the tool `input_schema` from the Pydantic model, set `tool_choice` to force that one tool, then parse the tool input back through Pydantic.

**Trade-off:** Strongest first-try shape validity via constrained decoding, versus asking for JSON in free text which can emit malformed output. Cost: slightly more wiring and a provider-specific call shape, which we hide behind the provider interface.

**Interview line:** "Free-text JSON hopes for a valid shape; forced tool use enforces it."

**My thinking:**
> _(write here)_

**Final call:** ACCEPTED

---

## Decision 5 — Retry policy

**Recommendation:** Max 2 retries (3 attempts total). On `ValidationError`, feed the validation error back to the model as a new turn ("Your previous output failed with these errors: {errors}. Return corrected JSON."). If it still fails after 3 attempts, return HTTP 422. Log retry count as a quality signal.

**Trade-off:** Feeding the error back gives the model an exact fix signal, so recovery is far higher than a blind retry. Cost: each retry adds tokens and latency, so the attempt count is capped.

**Interview line:** "Bounded retries with error feedback, and retry frequency is itself a metric I watch."

**My thinking:**
> _(write here)_

**Final call:** ACCEPTED

---

## Open questions / revisit later

- PII in logs: `name` and `email` on `TripRequest` must be redacted by the observability layer (Phase 6 guardrails owns the full policy).
- `EmailStr` adds the `email-validator` dependency; confirm we want strict email validation in Phase 1.

