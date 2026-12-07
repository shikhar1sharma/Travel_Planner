# Phase 1 note: structured outputs, prompting, first evals

**What we built.** `POST /plan` takes free text plus optional constraints and returns a
Pydantic-validated `Itinerary`. The model is called behind a `Provider` protocol with
forced tool use (schema = the tool). A provider-agnostic planner validates the output and
retries up to 3 times, feeding validation errors back each time. Cost, tokens, latency and
attempts are logged per request. An eval harness runs 17 cases through 6 code-based
constraint checks and reports pass rate and operational metrics.

**Why these choices.** Forced tool use gives schema-shaped output; Pydantic is the real
gate (the API does not enforce ranges/lengths), so the retry loop recovers the gap. The
itinerary total is a computed field, so a wrong total is unrepresentable and the model is
never asked for it. Schema enforces shape invariants; evals check feasibility.

**Baseline numbers (prompt v1, Haiku 4.5).** 11/17 passed (0.647). Cost ~$0.01/trip,
~1529in/1675out tokens, latency p50 11.4s / p95 19.1s. Failures concentrated in
`budget_respected` (4) and `no_time_overlap_within_day` (3); structure/inference checks all
passed. Budget is treated as a soft suggestion (Lisbon 45% over); transport segments overlap
the activity they lead to.

**What changes at scale.** Latency (~11s, one large non-streaming call) would move to
streaming and/or a smaller/distilled model; budget adherence would get a post-generation
repair step or a cheaper model fine-tuned on the constraint; evals would run in CI as a gate
and track pass rate per prompt version over time.
