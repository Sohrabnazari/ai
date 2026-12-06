#!/usr/bin/env python3
"""C16 controlled efficiency benchmark over recorded or fixture runs. Pure stdlib; offline.

Nothing here calls a model, reads a usage export, starts a process or reads a clock. Input is a golden task suite
and a set of already recorded runs (source `recorded` or `synthetic-fixture`). The runner:
  - rejects unequal task sets, unequal sample sizes, unknown tasks and live-looking sources;
  - scores quality per run (integer milli-points) from weighted golden checks;
  - aggregates usage with integers only, so totals are exact;
  - reports a cost saving as a "win" only when the quality gate passes;
  - emits report and chart data, plus a stable hash so a repeat run can be compared.

Reused: the cohort shape converts to schemas/efficiency-benchmark.schema.json (`to_efficiency_benchmark`).
See docs/r21-c16-context-routing-benchmark.md.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SUITE = ROOT / "registry" / "golden-task-suite.example.json"
DEFAULT_RUNS = ROOT / "registry" / "efficiency-benchmark-runs.example.json"

SCHEMA_VERSION = "1.0.0"
ARMS = ("baseline", "optimized")
SOURCES = ("recorded", "synthetic-fixture")
TOKEN_FIELDS = ("input", "output", "cache_creation_input", "cache_read_input")
STATUSES = ("succeeded", "failed", "cancelled")
VERIFICATIONS = ("passed", "failed", "not-run")
VERDICTS = ("win", "no_saving", "quality_gate_failed", "not_attributable")
# Allowed quality-gate range. A gate of 0 would pass any run, so the floors must be meaningful.
MIN_QUALITY_FLOOR_MILLI = 500
MAX_REGRESSION_CEILING_MILLI = 200
MILLI = 1000
BASIS = 10000


class BenchmarkError(ValueError):
    """Invalid, unequal or non-recorded input. Nothing is defaulted or repaired."""


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _int(value, name: str, minimum: int = 0) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        raise BenchmarkError(f"{name} must be an integer >= {minimum} (floats and booleans are rejected)")
    return value


def _text(value, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise BenchmarkError(f"{name} must be a non-empty string")
    return value


def validate_suite(suite: dict) -> None:
    """Gate range: min_mean and min_task quality 500..1000 milli, max_regression 0..200 milli."""
    if not isinstance(suite, dict) or suite.get("schema_version") != SCHEMA_VERSION:
        raise BenchmarkError("suite schema_version must be 1.0.0")
    _text(suite.get("suite_id"), "suite_id")
    _text(suite.get("revision"), "suite revision")
    if suite.get("synthetic") is not True:
        raise BenchmarkError("suite must declare synthetic: true; this layer carries no live evidence")
    gate = suite.get("quality_gate")
    if not isinstance(gate, dict):
        raise BenchmarkError("suite.quality_gate is required")
    for key in ("min_mean_quality_milli", "min_task_quality_milli"):
        value = _int(gate.get(key), f"quality_gate.{key}")
        if not MIN_QUALITY_FLOOR_MILLI <= value <= MILLI:
            raise BenchmarkError(f"quality_gate.{key} must be {MIN_QUALITY_FLOOR_MILLI}..{MILLI}; "
                                 "a vacuous gate is rejected")
    regression = _int(gate.get("max_regression_milli"), "quality_gate.max_regression_milli")
    if regression > MAX_REGRESSION_CEILING_MILLI:
        raise BenchmarkError(f"quality_gate.max_regression_milli must be 0..{MAX_REGRESSION_CEILING_MILLI}")
    _int(suite.get("runs_per_task"), "runs_per_task", 1)
    tasks = suite.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise BenchmarkError("suite.tasks must be a non-empty list")
    seen = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise BenchmarkError("each suite task must be an object")
        task_id = _text(task.get("task_id"), "task_id")
        if task_id in seen:
            raise BenchmarkError(f"duplicate task_id: {task_id}")
        seen.add(task_id)
        _text(task.get("kind"), f"{task_id}.kind")
        checks = task.get("checks")
        if not isinstance(checks, list) or not checks:
            raise BenchmarkError(f"{task_id}.checks must be a non-empty list")
        check_ids = set()
        for check in checks:
            if not isinstance(check, dict):
                raise BenchmarkError(f"{task_id}: each check must be an object")
            check_id = _text(check.get("check_id"), f"{task_id}.check_id")
            if check_id in check_ids:
                raise BenchmarkError(f"{task_id}: duplicate check_id {check_id}")
            check_ids.add(check_id)
            _int(check.get("weight"), f"{task_id}.{check_id}.weight", 1)


def _validate_run(run: dict, suite_tasks: dict) -> None:
    if not isinstance(run, dict):
        raise BenchmarkError("run must be an object")
    run_id = _text(run.get("run_id"), "run_id")
    if run.get("arm") not in ARMS:
        raise BenchmarkError(f"{run_id}: arm must be one of {ARMS}")
    task_id = run.get("task_id")
    if not isinstance(task_id, str) or task_id not in suite_tasks:
        raise BenchmarkError(f"{run_id}: task_id is not in the golden suite: {task_id!r}")
    _text(run.get("model_alias"), f"{run_id}.model_alias")
    tokens = run.get("tokens")
    if not isinstance(tokens, dict) or set(tokens) != set(TOKEN_FIELDS):
        raise BenchmarkError(f"{run_id}: tokens must have exactly {TOKEN_FIELDS}")
    for field in TOKEN_FIELDS:
        _int(tokens[field], f"{run_id}.tokens.{field}")
    _int(run.get("duration_ms"), f"{run_id}.duration_ms")
    _int(run.get("rework_count"), f"{run_id}.rework_count")
    _int(run.get("human_interventions"), f"{run_id}.human_interventions")
    if run.get("status") not in STATUSES:
        raise BenchmarkError(f"{run_id}: unknown status")
    if run.get("verification") not in VERIFICATIONS:
        raise BenchmarkError(f"{run_id}: unknown verification")
    passed = run.get("checks_passed")
    if not isinstance(passed, list) or not all(isinstance(p, str) for p in passed) or len(set(passed)) != len(passed):
        raise BenchmarkError(f"{run_id}: checks_passed must be a list without duplicates")
    unknown = set(passed) - {c["check_id"] for c in suite_tasks[task_id]["checks"]}
    if unknown:
        raise BenchmarkError(f"{run_id}: checks not defined for {task_id}: {sorted(unknown)}")


def validate_runs(runs_doc: dict, suite: dict) -> None:
    """Reject anything that would make the comparison unequal or not recorded."""
    validate_suite(suite)
    if not isinstance(runs_doc, dict) or runs_doc.get("schema_version") != SCHEMA_VERSION:
        raise BenchmarkError("runs schema_version must be 1.0.0")
    if runs_doc.get("source") not in SOURCES:
        raise BenchmarkError(f"runs source must be one of {SOURCES}; live runs are not accepted")
    _text(runs_doc.get("experiment_id"), "experiment_id")
    if runs_doc.get("suite_id") != suite["suite_id"] or runs_doc.get("suite_revision") != suite["revision"]:
        raise BenchmarkError("runs were recorded against a different suite id or revision")
    runs = runs_doc.get("runs")
    if not isinstance(runs, list) or not runs:
        raise BenchmarkError("runs must be a non-empty list")
    suite_tasks = {t["task_id"]: t for t in suite["tasks"]}
    run_ids = set()
    per = {arm: {} for arm in ARMS}
    for run in runs:
        _validate_run(run, suite_tasks)
        if run["run_id"] in run_ids:
            raise BenchmarkError(f"duplicate run_id: {run['run_id']}")
        run_ids.add(run["run_id"])
        per[run["arm"]][run["task_id"]] = per[run["arm"]].get(run["task_id"], 0) + 1
    base_ids, opt_ids = set(per["baseline"]), set(per["optimized"])
    if base_ids != opt_ids:
        raise BenchmarkError("unequal task sets: baseline-only "
                             f"{sorted(base_ids - opt_ids)}, optimized-only {sorted(opt_ids - base_ids)}")
    if base_ids != set(suite_tasks):
        raise BenchmarkError(f"runs must cover the whole golden suite; missing {sorted(set(suite_tasks) - base_ids)}")
    for task_id in sorted(suite_tasks):
        if per["baseline"][task_id] != per["optimized"][task_id]:
            raise BenchmarkError(f"unequal sample size for {task_id}: "
                                 f"{per['baseline'][task_id]} baseline vs {per['optimized'][task_id]} optimized")
        if per["baseline"][task_id] != suite["runs_per_task"]:
            raise BenchmarkError(f"{task_id} has {per['baseline'][task_id]} runs per arm, suite requires "
                                 f"{suite['runs_per_task']}")


def score_run(run: dict, task: dict) -> int:
    """Quality in integer milli-points (0..1000): weight of passed checks over total weight, rounded down.

    Assumption (the docs are silent): a run that did not succeed, or whose verification did not pass,
    scores 0, because passing checks on an unverified or failed run is not evidence of quality."""
    if run["status"] != "succeeded" or run["verification"] != "passed":
        return 0
    total = sum(c["weight"] for c in task["checks"])
    earned = sum(c["weight"] for c in task["checks"] if c["check_id"] in set(run["checks_passed"]))
    return earned * MILLI // total


def aggregate_usage(runs: list[dict]) -> dict:
    """Exact integer sums per token dimension, plus total, duration, rework and interventions."""
    totals = {field: 0 for field in TOKEN_FIELDS}
    for run in runs:
        for field in TOKEN_FIELDS:
            totals[field] += _int(run["tokens"][field], f"tokens.{field}")
    return {
        "runs": len(runs),
        "tokens": totals,
        "total_tokens": sum(totals.values()),
        "duration_ms": sum(_int(r["duration_ms"], "duration_ms") for r in runs),
        "rework_count": sum(_int(r["rework_count"], "rework_count") for r in runs),
        "human_interventions": sum(_int(r["human_interventions"], "human_interventions") for r in runs),
    }


def _arm_summary(runs: list[dict], tasks: dict) -> dict:
    scored = [(run, score_run(run, tasks[run["task_id"]])) for run in runs]
    quality_sum = sum(q for _, q in scored)
    per_task = {}
    for task_id in sorted(tasks):
        rows = [(r, q) for r, q in scored if r["task_id"] == task_id]
        usage = aggregate_usage([r for r, _ in rows])
        per_task[task_id] = {
            "sample_size": len(rows),
            "quality_sum_milli": sum(q for _, q in rows),
            "mean_quality_milli": sum(q for _, q in rows) // len(rows),
            "usage": usage,
        }
    usage = aggregate_usage(runs)
    return {
        "sample_size": len(runs),
        "quality_sum_milli": quality_sum,
        "mean_quality_milli": quality_sum // len(runs),
        "usage": usage,
        "mean_duration_ms": usage["duration_ms"] // len(runs),
        "tasks": per_task,
    }


def saving_basis_points(baseline_total: int, optimized_total: int) -> int:
    """(baseline - optimized) / baseline in basis points, rounded toward negative infinity. Integer only."""
    if baseline_total <= 0:
        raise BenchmarkError("baseline total tokens must be positive to compute a saving")
    return (baseline_total - optimized_total) * BASIS // baseline_total


def evaluate_gate(gate: dict, baseline: dict, optimized: dict) -> list[str]:
    """Reasons the optimized arm fails the quality gate. Empty means it passes."""
    failures = []
    if optimized["mean_quality_milli"] < gate["min_mean_quality_milli"]:
        failures.append("optimized mean quality below threshold")
    if baseline["mean_quality_milli"] - optimized["mean_quality_milli"] > gate["max_regression_milli"]:
        failures.append("optimized quality regressed against baseline beyond the allowed margin")
    for task_id, entry in optimized["tasks"].items():
        if entry["mean_quality_milli"] < gate["min_task_quality_milli"]:
            failures.append(f"task below minimum quality: {task_id}")
    return failures


def compare(runs_doc: dict, suite: dict) -> dict:
    """Compare baseline and optimized on equal task sets. Raises BenchmarkError on any inequality."""
    validate_runs(runs_doc, suite)
    tasks = {t["task_id"]: t for t in suite["tasks"]}
    arms = {arm: [r for r in runs_doc["runs"] if r["arm"] == arm] for arm in ARMS}
    baseline = _arm_summary(arms["baseline"], tasks)
    optimized = _arm_summary(arms["optimized"], tasks)
    observed = saving_basis_points(baseline["usage"]["total_tokens"], optimized["usage"]["total_tokens"])
    failures = evaluate_gate(suite["quality_gate"], baseline, optimized)
    mismatched = sorted(t for t in tasks if _models(arms["baseline"], t) != _models(arms["optimized"], t))
    if failures:
        verdict, claimed = "quality_gate_failed", None
    elif mismatched:
        # Different models on the same task: the saving cannot be attributed to the optimization alone.
        verdict, claimed = "not_attributable", None
    elif observed > 0:
        verdict, claimed = "win", observed
    else:
        verdict, claimed = "no_saving", None
    report = {
        "schema_version": SCHEMA_VERSION,
        "experiment_id": runs_doc["experiment_id"],
        "suite_id": suite["suite_id"],
        "suite_revision": suite["revision"],
        "synthetic": True,
        "source": runs_doc["source"],
        "task_ids": sorted(tasks),
        "runs_per_task": suite["runs_per_task"],
        "quality_gate": suite["quality_gate"],
        "baseline": baseline,
        "optimized": optimized,
        "comparison": {
            "observed_token_saving_bp": observed,
            "claimed_token_saving_bp": claimed,
            "verdict": verdict,
            "gate_failures": failures,
            "model_equivalent": not mismatched,
            "model_mismatch_tasks": mismatched,
            "quality_delta_milli": optimized["mean_quality_milli"] - baseline["mean_quality_milli"],
            "rework_delta": optimized["usage"]["rework_count"] - baseline["usage"]["rework_count"],
            "duration_delta_ms": optimized["usage"]["duration_ms"] - baseline["usage"]["duration_ms"],
        },
        "chart_data": chart_data(baseline, optimized),
        "runs": [dict(r, quality_milli=score_run(r, tasks[r["task_id"]]))
                 for r in sorted(runs_doc["runs"], key=lambda r: r["run_id"])],
        "limitations": [
            "Computed from recorded or synthetic fixture runs only; no live model call was made.",
            "Token totals count input, output, cache creation and cache read tokens equally; they are not prices.",
            "Sample sizes are small; a win here is not a statistical claim.",
        ],
    }
    report["report_sha256"] = sha256_text(canonical({k: v for k, v in report.items() if k != "report_sha256"}))
    return report


def _models(runs: list[dict], task_id: str) -> list[str]:
    return sorted({r["model_alias"] for r in runs if r["task_id"] == task_id})


def chart_data(baseline: dict, optimized: dict) -> dict:
    """Plot-ready series with fixed ordering. Values are integers; no rendering is done here."""
    task_ids = sorted(baseline["tasks"])
    return {
        "x": task_ids,
        "series": [
            {"id": "total_tokens", "unit": "tokens", "baseline": [baseline["tasks"][t]["usage"]["total_tokens"] for t in task_ids],
             "optimized": [optimized["tasks"][t]["usage"]["total_tokens"] for t in task_ids]},
            {"id": "mean_quality", "unit": "milli", "baseline": [baseline["tasks"][t]["mean_quality_milli"] for t in task_ids],
             "optimized": [optimized["tasks"][t]["mean_quality_milli"] for t in task_ids]},
            {"id": "duration", "unit": "ms", "baseline": [baseline["tasks"][t]["usage"]["duration_ms"] for t in task_ids],
             "optimized": [optimized["tasks"][t]["usage"]["duration_ms"] for t in task_ids]},
            {"id": "rework", "unit": "count", "baseline": [baseline["tasks"][t]["usage"]["rework_count"] for t in task_ids],
             "optimized": [optimized["tasks"][t]["usage"]["rework_count"] for t in task_ids]},
        ],
    }


def to_efficiency_benchmark(runs_doc: dict, suite: dict, created_at: str) -> dict:
    """Convert validated recorded runs to the existing schemas/efficiency-benchmark.schema.json shape."""
    validate_runs(runs_doc, suite)
    _text(created_at, "created_at")
    configs = runs_doc.get("configurations")
    if not isinstance(configs, dict) or set(configs) != set(ARMS):
        raise BenchmarkError("runs.configurations must have exactly baseline and optimized")
    for arm in ARMS:
        if not isinstance(configs[arm], dict) or set(configs[arm]) != {"routing", "max_concurrency", "context_policy"}:
            raise BenchmarkError(f"configurations.{arm} must have routing, max_concurrency and context_policy")

    def cohort(arm: str) -> dict:
        return {"configuration": configs[arm], "runs": [
            {"task_ref": r["task_id"], "model_alias": r["model_alias"], "tokens": dict(r["tokens"]),
             "duration_ms": r["duration_ms"], "status": r["status"], "verification": r["verification"],
             "rework_count": r["rework_count"], "human_interventions": r["human_interventions"]}
            for r in sorted(runs_doc["runs"], key=lambda r: r["run_id"]) if r["arm"] == arm]}

    return {"schema_version": SCHEMA_VERSION, "experiment_id": runs_doc["experiment_id"], "created_at": created_at,
            "synthetic": True,
            "task_set": {"id": suite["suite_id"], "revision": suite["revision"], "task_count": len(suite["tasks"])},
            "baseline": cohort("baseline"), "optimized": cohort("optimized"),
            "notes": ["Converted from recorded or fixture runs; no live model call."]}


def check_report(report: dict, suite: dict) -> list[str]:
    """Re-verify a report against the suite by recomputing it from the report's own runs.

    Token totals, quality, observed and claimed saving, the gate (taken from the suite, not the report), the
    model-equivalence rule, the verdict, the chart data and the hash are all recomputed and compared, so a
    forged report that was re-hashed still fails."""
    if not isinstance(report, dict) or report.get("schema_version") != SCHEMA_VERSION:
        return ["unsupported or missing schema_version"]
    errors = []
    body = {k: v for k, v in report.items() if k != "report_sha256"}
    if report.get("report_sha256") != sha256_text(canonical(body)):
        errors.append("report_sha256 does not match the report")
    try:
        recorded = report["runs"]
        if not isinstance(recorded, list):
            raise BenchmarkError("report.runs must be a list")
        runs_doc = {"schema_version": SCHEMA_VERSION, "experiment_id": report["experiment_id"],
                    "source": report["source"], "suite_id": report["suite_id"],
                    "suite_revision": report["suite_revision"],
                    "runs": [{k: v for k, v in r.items() if k != "quality_milli"} for r in recorded]}
        expected = compare(runs_doc, suite)
    except (BenchmarkError, KeyError, TypeError, AttributeError) as exc:
        return errors + [f"report cannot be recomputed from its runs and the suite: {exc}"]
    for key in sorted(set(expected) | set(report)):
        if key != "report_sha256" and expected.get(key) != report.get(key):
            errors.append(f"{key} does not match the value recomputed from the runs and the suite")
    verdict = report.get("comparison", {}).get("verdict") if isinstance(report.get("comparison"), dict) else None
    if verdict == "win" and expected["comparison"]["verdict"] != "win":
        errors.append("a win is claimed that the quality gate and equivalence rules do not support")
    return errors


def load_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        suite = load_json(Path(args[0]) if args else DEFAULT_SUITE)
        runs = load_json(Path(args[1]) if len(args) > 1 else DEFAULT_RUNS)
        report = compare(runs, suite)
    except (BenchmarkError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, sort_keys=True))
    errors = check_report(report, suite)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
