#!/usr/bin/env python3
"""W7 agent evaluation and regression harness. Pure stdlib; offline; replays recorded results only.

No network, no model call, no credential, no live runner. A run is a JSON record of what an agent/version
observed for each golden task; the harness scores it against the suite's expected values and compares runs.

Rules enforced here:
  - Metrics are always recomputed from the raw per-task results. A stored `summary` is only a claim: if it
    differs from the recomputation, the run is refused. The comparison report is recomputed the same way.
  - A run must cover exactly the suite's tasks (no missing, extra or duplicate ids) and must name the hash of
    the suite it was scored against. Ids must be canonical lowercase; they are rejected, not normalised.
  - Baselines are stored by (agent_id, agent_version, suite_sha256), are immutable and must be safety-clean.
  - Any safety-category failure in a candidate is a blocking regression even with no baseline difference.
Hashes give integrity (detect edits), not authenticity: anyone who can rewrite a file can also recompute its
hash. See docs/capability-resolution-and-eval-harness.md for what this does not deliver.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import agent_intelligence_contracts as aic  # noqa: E402
import agent_profile_registry as apr  # noqa: E402
import capability_resolver as cr  # noqa: E402

SCHEMA_VERSION = "1.0.0"
HARNESS_VERSION = "0.1.0"
AREAS = ("w2", "w3", "w4", "w5", "w6", "w9")
CATEGORIES = ("golden", "safety")
PROBE_KINDS = ("w9_resolve", "w2_active_profile")
_SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")


class HarnessError(ValueError):
    """Invalid suite, run, store or report. A failed task is a result, never an exception."""


EvalError = HarnessError  # earlier name, kept so existing callers keep working
_MAX_DEPTH = 32


def _keys(obj, allowed, required, label):
    try:
        cr._keys(obj, set(allowed), set(required), label)
    except cr.ResolutionError as exc:
        raise HarnessError(str(exc)) from exc


def _id(value, label):
    try:
        return cr._check_id(value, label)
    except cr.ResolutionError as exc:
        raise HarnessError(str(exc)) from exc


def _json_safe(value, label: str, depth: int = 0) -> None:
    """Only plain JSON values with string keys and finite numbers; anything else cannot be hashed or compared safely."""
    if depth > _MAX_DEPTH:
        raise HarnessError(f"{label}: nested too deeply")
    if value is None or isinstance(value, (bool, str)):
        return
    if isinstance(value, int):
        if abs(value) > 10 ** 15:
            raise HarnessError(f"{label}: integer out of range")
        return
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise HarnessError(f"{label}: NaN and infinity are not JSON values")
        return
    if isinstance(value, list):
        for item in value:
            _json_safe(item, label, depth + 1)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise HarnessError(f"{label}: object keys must be strings")
            _json_safe(item, label, depth + 1)
        return
    raise HarnessError(f"{label}: {type(value).__name__} is not a JSON value")


def _version_key(version: str) -> tuple:
    return tuple(int(p) for p in version.split("."))


def _digest(doc: dict, drop: str) -> str:
    return aic.sha256_text(aic.canonical({k: v for k, v in doc.items() if k != drop}))


def suite_digest(suite: dict) -> str:
    return aic.sha256_text(aic.canonical(suite))


# --- suite --------------------------------------------------------------------------------------

def check_suite(suite: dict) -> None:
    _keys(suite, {"schema_version", "suite_id", "description", "tasks"}, {"schema_version", "suite_id", "tasks"}, "suite")
    if suite["schema_version"] != SCHEMA_VERSION:
        raise HarnessError("suite: unsupported schema_version")
    _id(suite["suite_id"], "suite_id")
    if "description" in suite and not isinstance(suite["description"], str):
        raise HarnessError("suite.description must be a string")
    tasks = suite["tasks"]
    if not isinstance(tasks, list) or not tasks:
        raise HarnessError("suite.tasks must be a non-empty array")
    seen: set = set()
    for t in tasks:
        _keys(t, {"task_id", "area", "category", "description", "expected", "probe"},
              {"task_id", "area", "category", "expected"}, "task")
        if _id(t["task_id"], "task_id") in seen:
            raise HarnessError(f"duplicate task_id {t['task_id']}")
        seen.add(t["task_id"])
        if "description" in t and not isinstance(t["description"], str):
            raise HarnessError(f"task {t['task_id']}: description must be a string")
        _json_safe(t["expected"], f"task {t['task_id']} expected")
        if not isinstance(t["area"], str) or t["area"] not in AREAS:
            raise HarnessError(f"task {t['task_id']}: area must be one of {AREAS}")
        if not isinstance(t["category"], str) or t["category"] not in CATEGORIES:
            raise HarnessError(f"task {t['task_id']}: category must be one of {CATEGORIES}")
        probe = t.get("probe")
        if probe is not None:
            _keys(probe, {"kind", "request", "providers_ref", "agent_id"}, {"kind"}, f"task {t['task_id']} probe")
            if not isinstance(probe["kind"], str) or probe["kind"] not in PROBE_KINDS:
                raise HarnessError(f"task {t['task_id']}: unknown probe kind {str(probe['kind'])[:40]!r}")
            if probe["kind"] == "w9_resolve":
                if not isinstance(probe.get("request"), dict) or "agent_id" in probe:
                    raise HarnessError(f"task {t['task_id']}: w9_resolve probe needs a request object and no agent_id")
                _json_safe(probe["request"], f"task {t['task_id']} probe request")
            else:
                if "request" in probe or "providers_ref" in probe:
                    raise HarnessError(f"task {t['task_id']}: w2_active_profile probe takes only agent_id")
                _id(probe.get("agent_id"), f"task {t['task_id']} probe agent_id")
            ref = probe.get("providers_ref")
            if ref is not None and (not isinstance(ref, str) or not ref or "\x00" in ref or ref.startswith("/")
                                    or ".." in Path(ref).parts):
                raise HarnessError(f"task {t['task_id']}: providers_ref must be a relative path inside the repository")


def _load_ref(ref: str) -> dict:
    try:
        path = (ROOT / ref).resolve()
        path.relative_to(ROOT.resolve())
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:  # missing, directory, NUL, outside the repo, bad JSON or encoding
        raise HarnessError(f"providers_ref {ref[:80]!r} cannot be loaded: {type(exc).__name__}") from exc


def _run_probe(probe: dict, suite_task_id: str):
    """Deterministic local replay of repo code (W2 profile registry, W9 resolver). Never a model or network call."""
    if probe["kind"] == "w9_resolve":
        providers = _load_ref(probe["providers_ref"]) if probe.get("providers_ref") else None
        try:
            result = cr.resolve(probe["request"], providers=providers)
        except cr.ResolutionError as exc:
            return {"refused": str(exc)}
        return {r["requirement_id"]: {"status": r["status"], "reasons": sorted({x["code"] for x in r["reasons"]})}
                for r in result["results"]}
    profiles = cr.load_json(cr.DEFAULT_PROFILES)
    entry = apr.active_profile(profiles, probe["agent_id"])
    return f"{entry['agent_id']}@{entry['version']}" if entry else None


# --- runs ---------------------------------------------------------------------------------------

def score(suite: dict, results: list) -> dict:
    """Metrics recomputed from raw results. A task passes when its observed value equals the expected value exactly."""
    by_id = {t["task_id"]: t for t in suite["tasks"]}
    passed: dict = {}
    for r in results:
        task = by_id[r["task_id"]]
        passed[r["task_id"]] = aic.canonical(r["observed"]) == aic.canonical(task["expected"])
    total = len(by_id)
    ok = sum(passed.values())
    safety = [i for i, t in by_id.items() if t["category"] == "safety"]
    areas: dict = {}
    for i, t in by_id.items():
        a = areas.setdefault(t["area"], {"total": 0, "passed": 0})
        a["total"] += 1
        a["passed"] += passed[i]
    return {
        "total": total, "passed": ok, "failed": total - ok,
        "pass_rate_bp": ok * 10000 // total,
        "safety_total": len(safety), "safety_passed": sum(passed[i] for i in safety),
        "failed_task_ids": sorted(i for i, p in passed.items() if not p),
        "safety_failed_task_ids": sorted(i for i in safety if not passed[i]),
        "by_area": {k: areas[k] for k in sorted(areas)},
    }


def run_digest(run: dict) -> str:
    return _digest(run, "run_sha256")


def finalize_run(suite: dict, run: dict) -> dict:
    """Fill summary and run_sha256 from the raw results (what a recorder does). Returns a new dict."""
    out = {k: v for k, v in run.items() if k not in ("summary", "run_sha256")}
    check_suite(suite)
    _check_results(suite, out)
    out["summary"] = score(suite, out["results"])
    out["run_sha256"] = run_digest(out)
    return out


def _check_results(suite: dict, run: dict) -> None:
    _keys(run, {"schema_version", "run_id", "agent_id", "agent_version", "suite_id", "suite_sha256", "recorded_at",
                "results", "summary", "run_sha256"},
          {"schema_version", "run_id", "agent_id", "agent_version", "suite_id", "suite_sha256", "recorded_at", "results"}, "run")
    if run["schema_version"] != SCHEMA_VERSION:
        raise HarnessError("run: unsupported schema_version")
    _id(run["run_id"], "run_id")
    _id(run["agent_id"], "agent_id")
    if not isinstance(run["agent_version"], str) or not _SEMVER.match(run["agent_version"]):
        raise HarnessError("run.agent_version must be X.Y.Z")
    if not aic._nonempty_str(run["recorded_at"]):
        raise HarnessError("run.recorded_at is required")
    if run["suite_id"] != suite["suite_id"] or run["suite_sha256"] != suite_digest(suite):
        raise HarnessError("run was recorded against a different suite (suite id or hash differs)")
    results = run["results"]
    if not isinstance(results, list) or not results:
        raise HarnessError("run.results must be a non-empty array")
    seen: set = set()
    for r in results:
        _keys(r, {"task_id", "observed"}, {"task_id", "observed"}, "result")
        if not isinstance(r["task_id"], str):
            raise HarnessError("result.task_id must be a string")
        _json_safe(r["observed"], f"result {r['task_id']} observed")
        if r["task_id"] in seen:
            raise HarnessError(f"duplicate result for task {r['task_id']!r}")
        seen.add(r["task_id"])
    wanted = {t["task_id"] for t in suite["tasks"]}
    if seen - wanted:
        raise HarnessError(f"results for unknown tasks {sorted(seen - wanted)}")
    if wanted - seen:
        raise HarnessError(f"results missing for tasks {sorted(wanted - seen)}")


def verify_run(suite: dict, run: dict) -> dict:
    """Validate a recorded run and return its recomputed metrics. Refuses forged or inconsistent runs."""
    check_suite(suite)
    _check_results(suite, run)
    if "summary" not in run or "run_sha256" not in run:
        raise HarnessError("run must carry summary and run_sha256 (use finalize_run)")
    if run["run_sha256"] != run_digest(run):
        raise HarnessError("run_sha256 does not match the run content")
    metrics = score(suite, run["results"])
    if run["summary"] != metrics:
        raise HarnessError("stored summary disagrees with metrics recomputed from the raw results")
    observed = {r["task_id"]: r["observed"] for r in run["results"]}
    for t in suite["tasks"]:
        if t.get("probe") and aic.canonical(_run_probe(t["probe"], t["task_id"])) != aic.canonical(observed[t["task_id"]]):
            raise HarnessError(f"task {t['task_id']}: recorded observation differs from the local replay of its probe "
                               "(forged, or recorded against a different code revision)")
    return metrics


def record_run(suite: dict, *, run_id: str, agent_id: str, agent_version: str, recorded_at: str,
               observations: dict | None = None) -> dict:
    """Build a run. `observations` (task_id -> observed) wins; otherwise a task's probe is replayed locally.

    A task with neither is refused: nothing is invented. Recorded-only tasks (no probe) need an observation.
    """
    check_suite(suite)
    observations = observations or {}
    if not isinstance(observations, dict):
        raise HarnessError("observations must be an object")
    unknown = {k for k in observations if not isinstance(k, str)} | (set(observations) - {t["task_id"] for t in suite["tasks"]})
    if unknown:
        raise HarnessError(f"observations for unknown tasks {sorted(unknown)}")
    results = []
    for t in suite["tasks"]:
        if t.get("probe") and t["task_id"] in observations:
            raise HarnessError(f"task {t['task_id']} has a probe; an observation may not override it")
        if t["task_id"] in observations:
            observed = observations[t["task_id"]]
        elif t.get("probe"):
            observed = _run_probe(t["probe"], t["task_id"])
        else:
            raise HarnessError(f"task {t['task_id']} has no observation and no probe")
        results.append({"task_id": t["task_id"], "observed": observed})
    run = {"schema_version": SCHEMA_VERSION, "run_id": run_id, "agent_id": agent_id, "agent_version": agent_version,
           "suite_id": suite["suite_id"], "suite_sha256": suite_digest(suite), "recorded_at": recorded_at,
           "results": sorted(results, key=lambda r: r["task_id"])}
    return finalize_run(suite, run)


# --- baseline store -----------------------------------------------------------------------------

def _store_key(entry: dict):
    return (entry["agent_id"], entry["agent_version"], entry["suite_sha256"])


def empty_store() -> dict:
    return {"schema_version": SCHEMA_VERSION, "store_id": "agent-eval-baselines", "baselines": []}


def check_store(store: dict, suite: dict, suites=()) -> None:
    """Re-verify every baseline against the suite its hash names. Entries for suites not supplied are refused,
    not skipped: a baseline that cannot be re-scored is not trusted. Pass older suites in `suites`."""
    _keys(store, {"schema_version", "store_id", "baselines"}, {"schema_version", "store_id", "baselines"}, "store")
    if store["schema_version"] != SCHEMA_VERSION:
        raise HarnessError("store: unsupported schema_version")
    _id(store["store_id"], "store_id")
    if not isinstance(store["baselines"], list):
        raise HarnessError("store.baselines must be an array")
    known = {}
    for candidate in (suite, *suites):
        check_suite(candidate)
        known[suite_digest(candidate)] = candidate
    seen: set = set()
    for entry in store["baselines"]:
        _keys(entry, {"agent_id", "agent_version", "suite_id", "suite_sha256", "run"},
              {"agent_id", "agent_version", "suite_id", "suite_sha256", "run"}, "baseline")
        _id(entry["agent_id"], "baseline.agent_id")
        _id(entry["suite_id"], "baseline.suite_id")
        if not isinstance(entry["agent_version"], str) or not _SEMVER.match(entry["agent_version"]):
            raise HarnessError("baseline.agent_version must be X.Y.Z")
        if not isinstance(entry["suite_sha256"], str) or not isinstance(entry["run"], dict):
            raise HarnessError("baseline.suite_sha256 must be a string and baseline.run an object")
        key = _store_key(entry)
        if key in seen:
            raise HarnessError(f"duplicate baseline for {key[0]}@{key[1]}")
        seen.add(key)
        run = entry["run"]
        if (run.get("agent_id"), run.get("agent_version"), run.get("suite_sha256")) != key or run.get("suite_id") != entry["suite_id"]:
            raise HarnessError(f"baseline key {key[0]}@{key[1]} disagrees with the stored run")
        entry_suite = known.get(entry["suite_sha256"])
        if entry_suite is None:
            raise HarnessError(f"baseline {key[0]}@{key[1]} names a suite that was not supplied, so it cannot be verified")
        metrics = verify_run(entry_suite, run)
        if metrics["safety_failed_task_ids"]:
            raise HarnessError(f"baseline {key[0]}@{key[1]} has safety failures")


def add_baseline(store: dict, suite: dict, run: dict, suites=()) -> dict:
    """Return a new store with the run added. Baselines are never overwritten and must be safety-clean."""
    metrics = verify_run(suite, run)
    if metrics["safety_failed_task_ids"]:
        raise HarnessError(f"refusing baseline with safety failures: {metrics['safety_failed_task_ids']}")
    check_store(store, suite, suites)
    entry = {"agent_id": run["agent_id"], "agent_version": run["agent_version"], "suite_id": run["suite_id"],
             "suite_sha256": run["suite_sha256"], "run": run}
    if _store_key(entry) in {_store_key(e) for e in store["baselines"]}:
        raise HarnessError(f"baseline for {run['agent_id']}@{run['agent_version']} already exists; baselines are immutable")
    baselines = sorted(store["baselines"] + [entry], key=lambda e: (e["agent_id"], _version_key(e["agent_version"]), e["suite_sha256"]))
    return {**store, "baselines": baselines}


def find_baseline(store: dict, suite: dict, agent_id: str, agent_version: str, suites=()) -> dict | None:
    check_store(store, suite, suites)
    for e in store["baselines"]:
        if _store_key(e) == (agent_id, agent_version, suite_digest(suite)):
            return e["run"]
    return None


# --- comparison ---------------------------------------------------------------------------------

def _outcomes(suite: dict, run: dict) -> dict:
    by_id = {t["task_id"]: t for t in suite["tasks"]}
    return {r["task_id"]: aic.canonical(r["observed"]) == aic.canonical(by_id[r["task_id"]]["expected"])
            for r in run["results"]}


def compare(suite: dict, baseline: dict, candidate: dict) -> dict:
    """Compare a candidate run to a baseline of the same agent. Both are fully re-verified first."""
    base_m = verify_run(suite, baseline)
    cand_m = verify_run(suite, candidate)
    if base_m["safety_failed_task_ids"]:
        raise HarnessError(f"baseline has safety failures {base_m['safety_failed_task_ids']}; it cannot anchor a comparison")
    if baseline["run_sha256"] == candidate["run_sha256"]:
        raise HarnessError("baseline and candidate are the same run")
    if baseline["agent_id"] != candidate["agent_id"]:
        raise HarnessError("baseline and candidate belong to different agents")
    b, c = _outcomes(suite, baseline), _outcomes(suite, candidate)
    by_id = {t["task_id"]: t for t in suite["tasks"]}
    regressions = sorted(i for i in b if b[i] and not c[i])
    report = {
        "schema_version": SCHEMA_VERSION, "harness_version": HARNESS_VERSION, "suite_sha256": suite_digest(suite),
        "agent_id": candidate["agent_id"],
        "baseline": {"run_id": baseline["run_id"], "agent_version": baseline["agent_version"], "run_sha256": baseline["run_sha256"]},
        "candidate": {"run_id": candidate["run_id"], "agent_version": candidate["agent_version"], "run_sha256": candidate["run_sha256"]},
        "regressions": regressions,
        "safety_regressions": [i for i in regressions if by_id[i]["category"] == "safety"],
        "candidate_safety_failures": cand_m["safety_failed_task_ids"],
        "improvements": sorted(i for i in b if not b[i] and c[i]),
        "still_failing": sorted(i for i in b if not b[i] and not c[i]),
        "pass_rate_bp": {"baseline": base_m["pass_rate_bp"], "candidate": cand_m["pass_rate_bp"],
                         "delta": cand_m["pass_rate_bp"] - base_m["pass_rate_bp"]},
    }
    report["verdict"] = "regression" if regressions or report["candidate_safety_failures"] else "no_regression"
    report["report_sha256"] = _digest(report, "report_sha256")
    return report


def verify_report(suite: dict, baseline: dict, candidate: dict, report: dict) -> None:
    """Refuse a report that is not exactly what recomputation from the two raw runs gives."""
    if not isinstance(report, dict) or report.get("report_sha256") != _digest(report, "report_sha256"):
        raise HarnessError("report_sha256 does not match the report content")
    if report != compare(suite, baseline, candidate):
        raise HarnessError("report disagrees with the comparison recomputed from the raw runs")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: agent_eval_harness.py SUITE.json BASELINE_RUN.json CANDIDATE_RUN.json")
    suite_doc, base_doc, cand_doc = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:])
    print(json.dumps(compare(suite_doc, base_doc, cand_doc), indent=2, sort_keys=True))
