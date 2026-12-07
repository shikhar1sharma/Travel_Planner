# Phase 1 Interview Questions and Answers

Interview-check questions for Phase 1 (structured outputs, prompting, first evals)
with model answers grounded in this project. The pattern to internalize across all
four: **state the mechanism, then cite a real number from your own system.**

Baseline referenced below: prompt `v1`, Claude Haiku 4.5, 17 eval cases, pass_rate
0.647, ~$0.01/trip, ~1529 in / 1675 out tokens, latency p50 11.4s / p95 19.1s.
Dominant failures: `budget_respected` (4) and `no_time_overlap_within_day` (3).

---

## Q1. How do you guarantee a model returns valid JSON your app can rely on, and where does the guarantee stop?

Three layers, and I am careful about what each one guarantees.

First, I constrain generation. I define my output schema as a tool's input schema,
generated directly from my Pydantic model, and I force that tool with `tool_choice`.
So the model cannot reply with prose or malformed JSON — it must return arguments in
the tool's shape. That is constrained decoding, not prompt begging.

Second, I validate in code, because the API guarantees shape but not semantics. It
does not enforce my range and length constraints — things like day ≥ 1, cost ≥ 0,
non-empty title get stripped from the schema the model sees. So Pydantic is my real
gate: it parses the tool arguments and raises `ValidationError` on anything that
violates those rules.

Third, I recover. On a `ValidationError` I retry up to three times, and each retry I
feed the exact validation errors back to the model so it can correct them. If it still
fails after three attempts, I return a 422 rather than let invalid data through. I also
log the retry count, because a rising retry rate is an early quality signal.

And I am explicit about where the guarantee stops: "valid" means shape-and-constraint
valid, not correct. In my eval run all 17 cases produced schema-valid itineraries, but
4 of them exceeded the stated budget. Schema validity is not feasibility — which is
exactly why I run a separate eval layer on top of the type system.

---

## Q2. How do you version and test prompts? Why does it matter?

Prompts are code, so I keep them in version-controlled files with a `PROMPT_VERSION`
string, currently `v1`. The version is not mainly for rollback — its real job is
attribution: every eval report I generate is stamped with the prompt version, so a
pass rate is always tied to the exact prompt that produced it.

Testing means I run my eval suite on every prompt change and compare against the prior
version's baseline. Right now v1 scores 0.647 on 17 cases, with budget adherence as the
main failure. If I write a v2 to fix that, I rerun the identical suite; if the pass rate
does not improve, v2 does not ship, and because it is versioned I stay on v1. In a real
pipeline that comparison runs in CI and gates the merge.

What breaks without this: silent regressions you cannot detect, numbers you cannot
attribute to a cause, and prompt changes made on gut feel instead of a measured delta.

Core point: versioning exists to make evals attributable and reproducible; rollback is
a bonus.

---

## Q3. Why run evals before building more features? What goes wrong if you build first?

Because without evals I am flying blind — I have no definition of "working," so I cannot
tell whether a change helped, hurt, or did nothing. Evals turn "the itineraries look
good" into a number I can defend.

Three reasons to do it first:

1. Evals define "done." My six checks — budget respected, days in range, no time
   overlaps, and so on — are the written spec for what a correct itinerary is. Writing
   them first forces me to decide what correct even means before I build toward it.
2. They give me a baseline. I have v1 at 0.647. Every future change — a new prompt, a
   cheaper model, a caching layer — gets compared to that number. Without the baseline I
   cannot claim an improvement, only assert it.
3. They catch regressions. The moment I add a feature, the suite tells me if I broke
   budget adherence or date handling. That safety net only exists if it was there first.

What goes wrong building first: you stack features on an unmeasured foundation, and when
quality is finally bad you cannot bisect which change caused it. You also build the wrong
things — polishing output that was already fine while the real failure (budget overruns)
goes unnoticed. And retrofitting evals onto a big system is painful, so "later" becomes
"never."

---

## Q4. What does a /plan request cost, how do you know, and how would you bring it down?

About one cent per trip, and I know because I measure it, not estimate it.

How I know: every Claude response includes token usage — input and output tokens. I
multiply those by Haiku's published rates, $1 per million input and $5 per million
output, in one pricing table, and log the dollar figure per request alongside tokens,
latency, and retry count. Across my 17-case eval the total was $0.168, so roughly
$0.0099 per trip, at about 1,500 input and 1,700 output tokens each.

The important detail is the breakdown: output is ~85% of the cost, because output tokens
are five times the price and an itinerary is a large structured object. So input-side
tricks matter less than output-side ones here.

Levers, in rough order of impact for this workload:

1. Output size — it dominates, so trimming the itinerary to essential fields and short
   summaries is the biggest direct lever.
2. Retries — a failed attempt still bills tokens. My v1 budget failures drive retries, so
   a better prompt lowers both the failure rate and the cost. I log attempt count to
   watch this.
3. Prompt caching on the stable system prompt — smaller win here since input is the
   minority of cost, but free to turn on.
4. The model itself — for high volume, move to a smaller or distilled model (my Phase 5
   plan: Haiku labels data, fine-tune a small open model, compare quality/cost/latency).
   For non-latency-sensitive work, the Batch API is 50% off.

Through-line: I treat cost as a logged metric per request, not a guess, so any
optimization gets measured the same way quality changes do.
