"""Eval runner: run cases through the planner, apply checks, report numbers.

Run against the real model:
    uv run python -m evals.runner

Writes a JSON report to evals/reports/ and prints a summary table. The runner
is provider-agnostic; main() uses ClaudeProvider, but tests inject a fake.
"""

from __future__ import annotations

import json
import statistics
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from evals.cases import CASES, EvalCase
from src.planner import PlanningError, plan_trip
from src.prompts.plan import PROMPT_VERSION
from src.providers.base import Provider

REPORTS_DIR = Path(__file__).parent / "reports"


@dataclass
class CaseOutcome:
    id: str
    status: str  # "pass" | "fail" | "error"
    failures: list[str] = field(default_factory=list)
    attempts: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None
    latency_ms: float | None = None


def _percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    k = max(0, min(len(ordered) - 1, round(pct / 100 * (len(ordered) - 1))))
    return round(ordered[k], 2)


def run_case(case: EvalCase, provider: Provider, max_attempts: int = 3) -> CaseOutcome:
    try:
        result = plan_trip(case.request, provider, max_attempts=max_attempts)
    except PlanningError as exc:
        # Could not even produce a valid itinerary within the retry budget.
        return CaseOutcome(id=case.id, status="error", failures=[f"generation: {exc.last_error}"])

    failures: list[str] = []
    for check in case.checks:
        try:
            reason = check(case.request, result.itinerary)
        except Exception as exc:  # a check itself blew up
            reason = f"{check.__name__} raised {type(exc).__name__}: {exc}"
        if reason:
            failures.append(f"{check.__name__}: {reason}")

    return CaseOutcome(
        id=case.id,
        status="pass" if not failures else "fail",
        failures=failures,
        attempts=result.attempts,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        cost_usd=result.cost_usd,
        latency_ms=result.latency_ms,
    )


def run_evals(provider: Provider, cases: list[EvalCase] = CASES, max_attempts: int = 3) -> dict:
    outcomes = [run_case(c, provider, max_attempts) for c in cases]

    passed = [o for o in outcomes if o.status == "pass"]
    completed = [o for o in outcomes if o.status != "error"]  # produced an itinerary
    latencies = [o.latency_ms for o in completed if o.latency_ms is not None]

    # per-check pass/fail tallies (only over cases that produced an itinerary)
    per_check: dict[str, dict[str, int]] = {}
    for o in completed:
        failed_checks = {f.split(":", 1)[0] for f in o.failures}
        case = next(c for c in cases if c.id == o.id)
        for check in case.checks:
            tally = per_check.setdefault(check.__name__, {"pass": 0, "fail": 0})
            tally["fail" if check.__name__ in failed_checks else "pass"] += 1

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model": getattr(provider, "model", "unknown"),
        "prompt_version": PROMPT_VERSION,
        "total_cases": len(outcomes),
        "passed": len(passed),
        "failed": sum(1 for o in outcomes if o.status == "fail"),
        "errored": sum(1 for o in outcomes if o.status == "error"),
        "pass_rate": round(len(passed) / len(outcomes), 3) if outcomes else 0.0,
        "total_cost_usd": round(sum(o.cost_usd or 0 for o in completed), 6),
        "avg_input_tokens": round(statistics.mean([o.input_tokens for o in completed]), 1) if completed else 0,
        "avg_output_tokens": round(statistics.mean([o.output_tokens for o in completed]), 1) if completed else 0,
        "latency_ms_p50": _percentile(latencies, 50),
        "latency_ms_p95": _percentile(latencies, 95),
        "per_check": per_check,
        "cases": [asdict(o) for o in outcomes],
    }
    return report


def _print_summary(report: dict) -> None:
    print(f"\nEval: {report['model']} / prompt {report['prompt_version']}")
    print(f"  {report['passed']}/{report['total_cases']} passed "
          f"(fail={report['failed']}, error={report['errored']}), pass_rate={report['pass_rate']}")
    print(f"  cost=${report['total_cost_usd']}  "
          f"avg_tokens={report['avg_input_tokens']}in/{report['avg_output_tokens']}out  "
          f"latency p50={report['latency_ms_p50']}ms p95={report['latency_ms_p95']}ms")
    print("  per-check:")
    for name, tally in report["per_check"].items():
        print(f"    {name}: {tally['pass']} pass / {tally['fail']} fail")
    for case in report["cases"]:
        if case["status"] != "pass":
            print(f"  [{case['status'].upper()}] {case['id']}: {case['failures']}")


def save_report(report: dict) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = REPORTS_DIR / f"report-{report['prompt_version']}-{stamp}.json"
    path.write_text(json.dumps(report, indent=2))
    return path


def main() -> None:
    from src.config import settings
    from src.providers.claude import ClaudeProvider

    provider = ClaudeProvider(model=settings.model)
    report = run_evals(provider, max_attempts=settings.max_attempts)
    path = save_report(report)
    _print_summary(report)
    print(f"\nreport written to {path}")


if __name__ == "__main__":
    main()
