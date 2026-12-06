import copy
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import efficiency_benchmark_runner as ebr  # noqa: E402
import skill_context_router as scr  # noqa: E402

try:
    import jsonschema
except ImportError:  # CI may not have it; the logic tests still run
    jsonschema = None


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def schema(name):
    return load(f"schemas/{name}.schema.json")


def check_schema(name, instance):
    if jsonschema is None:
        raise unittest.SkipTest("jsonschema not installed")
    jsonschema.Draft202012Validator(schema(name)).validate(instance)


FIXTURE = load("registry/skill-context-routing.example.json")
SUITE = load("registry/golden-task-suite.example.json")
RUNS = load("registry/efficiency-benchmark-runs.example.json")


def request(**over):
    base = copy.deepcopy(FIXTURE["request"])
    base.update(over)
    return base


def route(candidates=None, **over):
    candidates = copy.deepcopy(FIXTURE["candidates"]) if candidates is None else candidates
    return scr.route_context(request(**over), candidates), candidates


def omitted(result, reason):
    return [o["source_id"] for o in result["omissions"] if o["reason"] == reason]


class R21RoutingTests(unittest.TestCase):
    def test_fixture_routes_and_self_checks(self):
        result, candidates = route()
        self.assertEqual(scr.check_routing_result(result, candidates), [])
        self.assertEqual([i["source_id"] for i in result["included"]], ["skill:code-review", "skill:test-writing"])

    def test_scope_never_crosses_requested_scope(self):
        result, _ = route()
        for item in result["included"]:
            self.assertIn(item["scope"], {"global", "project"})
        self.assertIn("skill:private-notes", omitted(result, "out_of_scope"))
        self.assertIn("skill:beta-deploy", omitted(result, "other_project"))

    def test_private_scope_is_included_only_when_requested(self):
        result, _ = route(allowed_scopes=["global", "project", "private"], budget_tokens=2000, top_k=9)
        self.assertIn("skill:private-notes", [i["source_id"] for i in result["included"]])

    def test_secret_and_quarantined_never_included_and_ids_redacted(self):
        result, _ = route(allowed_scopes=["global", "project", "private"], budget_tokens=100000, top_k=50)
        ids = {i["source_id"] for i in result["included"]}
        self.assertNotIn("file:alpha/ci-token", ids)
        self.assertNotIn("file:alpha/draft-skill", ids)
        self.assertEqual(len(omitted(result, "secret")), 1)
        self.assertEqual(len(omitted(result, "quarantined")), 1)
        self.assertTrue(all(sid.startswith("redacted-") for sid in omitted(result, "secret") + omitted(result, "quarantined")))
        self.assertNotIn("ci-token", json.dumps(result))

    def test_other_project_source_never_included_even_with_high_priority(self):
        candidates = copy.deepcopy(FIXTURE["candidates"])
        for c in candidates:
            if c["source_id"] == "skill:beta-deploy":
                c["priority"] = 999999
        result, _ = route(candidates, allowed_scopes=["global", "project", "private"], budget_tokens=100000, top_k=50)
        self.assertNotIn("skill:beta-deploy", [i["source_id"] for i in result["included"]])

    def test_budget_enforced_and_omissions_report_tokens(self):
        result, _ = route()
        self.assertLessEqual(result["totals"]["tokens_included"], 220)
        self.assertEqual(result["compile_result"]["package"]["budget"]["used"], result["totals"]["tokens_included"])
        budget = [o for o in result["omissions"] if o["reason"] == "budget"]
        self.assertTrue(budget)
        self.assertTrue(all(o["tokens"] > 0 for o in budget))
        self.assertEqual(result["totals"]["tokens_omitted"], sum(o["tokens"] for o in result["omissions"]))

    def test_tiny_budget_includes_nothing_and_reports_everything_relevant(self):
        result, candidates = route(budget_tokens=1)
        self.assertEqual(result["included"], [])
        self.assertIn("skill:code-review", omitted(result, "budget"))
        self.assertEqual(scr.check_routing_result(result, candidates), [])

    def test_every_candidate_is_included_or_omitted_exactly_once(self):
        result, candidates = route()
        accounted = [i["source_id"] for i in result["included"]] + [o["source_id"] for o in result["omissions"]]
        self.assertEqual(len(accounted), len(candidates))
        self.assertEqual(result["totals"]["candidates"], len(candidates))

    def test_top_k_and_not_relevant_reasons(self):
        result, _ = route(top_k=1)
        self.assertEqual(len(result["included"]), 1)
        self.assertIn("top_k", {o["reason"] for o in result["omissions"]})
        self.assertIn("skill:release-notes", omitted(result, "not_relevant"))

    def test_duplicate_content_reported(self):
        candidates = copy.deepcopy(FIXTURE["candidates"])
        result, _ = route(candidates, budget_tokens=2000, top_k=9)
        self.assertIn("file:alpha/review-guide-copy.md", omitted(result, "duplicate"))

    def test_provenance_for_every_included_item(self):
        result, _ = route()
        for item in result["included"]:
            for key in ("kind", "trust", "revision", "content_sha256", "score", "matched_terms", "tokens"):
                self.assertTrue(item[key] not in (None, "", []), key)
            self.assertEqual(item["content_sha256"], result["compile_result"]["content_sha256"][item["source_id"]])

    def test_deterministic_across_input_order_and_repeat(self):
        first, candidates = route()
        for seed in range(5):
            shuffled = copy.deepcopy(candidates)
            random.Random(seed).shuffle(shuffled)
            again = scr.route_context(request(), shuffled)
            self.assertEqual(again, first)
            self.assertEqual(again["context_sha256"], first["context_sha256"])

    def test_hash_changes_when_content_scope_or_budget_changes(self):
        base, candidates = route()
        changed = copy.deepcopy(candidates)
        changed[0]["content"] += " edited"
        self.assertNotEqual(scr.route_context(request(), changed)["context_sha256"], base["context_sha256"])
        self.assertNotEqual(route(budget_tokens=300)[0]["context_sha256"], base["context_sha256"])
        self.assertNotEqual(route(allowed_scopes=["global"])[0]["context_sha256"], base["context_sha256"])

    def test_relevance_beats_priority_in_budget_fill(self):
        candidates = copy.deepcopy(FIXTURE["candidates"])
        for c in candidates:
            if c["source_id"] == "skill:alpha-deploy":
                c["priority"] = 999999
        result, _ = route(candidates, budget_tokens=140, top_k=9)
        self.assertEqual([i["source_id"] for i in result["included"]], ["skill:code-review"])

    # ---- negative: tampered results and bad input ----

    def test_check_rejects_out_of_scope_item_injected(self):
        result, candidates = route()
        result["included"][0]["scope"] = "private"
        self.assertTrue(scr.check_routing_result(result, candidates))

    def test_check_rejects_inclusion_of_secret_candidate(self):
        result, candidates = route()
        secret = next(c for c in candidates if c["sensitivity"] == "secret")
        result["included"].append({"source_id": secret["source_id"], "kind": "file", "scope": "project",
                                   "trust": "reviewed", "revision": "x", "content_sha256": "a" * 64, "tokens": 1,
                                   "score": 1, "matched_terms": ["review"]})
        self.assertTrue(scr.check_routing_result(result, candidates))

    def test_check_rejects_missing_provenance(self):
        result, candidates = route()
        del result["included"][0]["revision"]
        self.assertTrue(any("provenance" in e for e in scr.check_routing_result(result, candidates)))

    def test_check_rejects_budget_overrun(self):
        result, candidates = route()
        result["request"]["budget_tokens"] = 10
        self.assertTrue(scr.check_routing_result(result, candidates))

    def test_check_rejects_dropped_omission(self):
        result, candidates = route()
        result["omissions"].pop()
        self.assertTrue(scr.check_routing_result(result, candidates))

    def test_check_rejects_hash_tamper(self):
        result, candidates = route()
        result["context_sha256"] = "0" * 64
        self.assertTrue(any("context_sha256" in e for e in scr.check_routing_result(result, candidates)))

    def test_check_rejects_content_hash_tamper(self):
        result, candidates = route()
        result["included"][0]["content_sha256"] = "f" * 64
        self.assertTrue(scr.check_routing_result(result, candidates))

    def test_bad_input_raises(self):
        with self.assertRaises(scr.RoutingError):
            route(budget_tokens=0)
        with self.assertRaises(scr.RoutingError):
            route(allowed_scopes=[])
        with self.assertRaises(scr.RoutingError):
            route(allowed_scopes=["everything"])
        with self.assertRaises(scr.RoutingError):
            route(query="  ")
        with self.assertRaises(scr.RoutingError):
            route(created_at="")
        bad = copy.deepcopy(FIXTURE["candidates"])
        bad.append(copy.deepcopy(bad[0]))
        with self.assertRaises(scr.RoutingError):
            route(bad)
        bad = copy.deepcopy(FIXTURE["candidates"])
        bad[0]["kind"] = "tool"
        with self.assertRaises(scr.RoutingError):
            route(bad)
        bad = copy.deepcopy(FIXTURE["candidates"])
        bad[0]["priority"] = True
        with self.assertRaises(scr.RoutingError):
            route(bad)

    def test_schemas_validate_fixture_and_result(self):
        result, _ = route()
        check_schema("skill-context-routing-fixture", FIXTURE)
        check_schema("skill-context-routing-result", result)
        check_schema("context-compile-result", result["compile_result"])

    def test_cli_exits_zero_on_fixture(self):
        import contextlib
        import io
        for entry in (scr, ebr):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(entry.main([]), 0)


def runs_with(mutate):
    doc = copy.deepcopy(RUNS)
    mutate(doc)
    return doc


def suite_with(mutate):
    doc = copy.deepcopy(SUITE)
    mutate(doc)
    return doc


class C16BenchmarkTests(unittest.TestCase):
    def test_fixture_reports_win_with_passing_gate(self):
        report = ebr.compare(RUNS, SUITE)
        self.assertEqual(report["comparison"]["verdict"], "win")
        self.assertEqual(report["comparison"]["claimed_token_saving_bp"], report["comparison"]["observed_token_saving_bp"])
        self.assertEqual(ebr.check_report(report, SUITE), [])

    def test_usage_aggregation_is_exact_integers(self):
        report = ebr.compare(RUNS, SUITE)
        for arm in ebr.ARMS:
            expected = sum(sum(r["tokens"].values()) for r in RUNS["runs"] if r["arm"] == arm)
            self.assertEqual(report[arm]["usage"]["total_tokens"], expected)
            self.assertIsInstance(report[arm]["usage"]["total_tokens"], int)
        self.assertEqual(report["baseline"]["usage"]["total_tokens"], 324300)
        self.assertEqual(report["optimized"]["usage"]["total_tokens"], 280900)
        self.assertEqual(report["comparison"]["observed_token_saving_bp"], 1338)

    def test_aggregation_rejects_floats_bools_and_negatives(self):
        for bad in (1.5, True, -1, "5"):
            doc = runs_with(lambda d: d["runs"][0]["tokens"].update(input=bad))
            with self.assertRaises(ebr.BenchmarkError):
                ebr.compare(doc, SUITE)

    def test_large_numbers_stay_exact(self):
        doc = runs_with(lambda d: d["runs"][0]["tokens"].update(input=10 ** 15 + 1))
        report = ebr.compare(doc, SUITE)
        self.assertEqual(report["baseline"]["usage"]["tokens"]["input"],
                         sum(r["tokens"]["input"] for r in doc["runs"] if r["arm"] == "baseline"))

    def test_quality_scoring_weights_and_zero_for_unverified(self):
        task = SUITE["tasks"][0]  # weights 3, 2, 1
        run = copy.deepcopy(RUNS["runs"][0])
        run["checks_passed"] = ["tests-pass", "scope-kept"]
        self.assertEqual(ebr.score_run(run, task), 4 * 1000 // 6)
        run["verification"] = "failed"
        self.assertEqual(ebr.score_run(run, task), 0)
        run["verification"] = "passed"
        run["status"] = "failed"
        self.assertEqual(ebr.score_run(run, task), 0)

    def test_rejects_unequal_task_sets(self):
        doc = runs_with(lambda d: d.update(runs=[r for r in d["runs"] if not (r["arm"] == "optimized" and r["task_id"] == "gt-review-01")]))
        with self.assertRaisesRegex(ebr.BenchmarkError, "unequal task sets"):
            ebr.compare(doc, SUITE)

    def test_rejects_extra_task_in_one_arm(self):
        def mutate(d):
            d["runs"][-1]["task_id"] = "gt-unknown-99"
        with self.assertRaises(ebr.BenchmarkError):
            ebr.compare(runs_with(mutate), SUITE)

    def test_rejects_unequal_sample_sizes(self):
        doc = runs_with(lambda d: d.update(runs=[r for r in d["runs"] if r["run_id"] != "o-bug-2"]))
        with self.assertRaisesRegex(ebr.BenchmarkError, "unequal sample size"):
            ebr.compare(doc, SUITE)

    def test_rejects_partial_suite_coverage(self):
        keep = lambda r: r["task_id"] != "gt-review-01"
        doc = runs_with(lambda d: d.update(runs=[r for r in d["runs"] if keep(r)]))
        with self.assertRaisesRegex(ebr.BenchmarkError, "whole golden suite"):
            ebr.compare(doc, SUITE)

    def test_rejects_other_suite_revision_and_live_source(self):
        with self.assertRaises(ebr.BenchmarkError):
            ebr.compare(runs_with(lambda d: d.update(suite_revision="other")), SUITE)
        for source in ("live", "api", ""):
            with self.assertRaises(ebr.BenchmarkError):
                ebr.compare(runs_with(lambda d: d.update(source=source)), SUITE)

    def test_rejects_duplicate_run_id_and_unknown_check(self):
        with self.assertRaises(ebr.BenchmarkError):
            ebr.compare(runs_with(lambda d: d["runs"][1].update(run_id=d["runs"][0]["run_id"])), SUITE)
        with self.assertRaises(ebr.BenchmarkError):
            ebr.compare(runs_with(lambda d: d["runs"][0].update(checks_passed=["not-a-check"])), SUITE)

    def test_quality_gate_blocks_saving_claim(self):
        def degrade(d):
            for r in d["runs"]:
                if r["arm"] == "optimized":
                    r["checks_passed"] = r["checks_passed"][:1]
        report = ebr.compare(runs_with(degrade), SUITE)
        cmp_ = report["comparison"]
        self.assertEqual(cmp_["verdict"], "quality_gate_failed")
        self.assertIsNone(cmp_["claimed_token_saving_bp"])
        self.assertGreater(cmp_["observed_token_saving_bp"], 0)
        self.assertTrue(cmp_["gate_failures"])
        self.assertEqual(ebr.check_report(report, SUITE), [])

    def test_failed_verification_in_optimized_blocks_win(self):
        doc = runs_with(lambda d: d["runs"][6].update(verification="failed"))
        report = ebr.compare(doc, SUITE)
        self.assertNotEqual(report["comparison"]["verdict"], "win")
        self.assertIsNone(report["comparison"]["claimed_token_saving_bp"])

    def test_regression_beyond_margin_blocks_win_even_above_threshold(self):
        suite = suite_with(lambda s: s["quality_gate"].update(min_mean_quality_milli=500, min_task_quality_milli=500,
                                                              max_regression_milli=0))
        doc = runs_with(lambda d: d["runs"][6].update(checks_passed=["tests-pass"]))
        report = ebr.compare(doc, suite)
        self.assertEqual(report["comparison"]["verdict"], "quality_gate_failed")

    def test_no_saving_is_not_a_win(self):
        def mutate(d):
            for r in d["runs"]:
                if r["arm"] == "optimized":
                    r["tokens"]["input"] += 10 ** 6
        report = ebr.compare(runs_with(mutate), SUITE)
        self.assertEqual(report["comparison"]["verdict"], "no_saving")
        self.assertIsNone(report["comparison"]["claimed_token_saving_bp"])
        self.assertLess(report["comparison"]["observed_token_saving_bp"], 0)

    def test_check_report_rejects_forged_win(self):
        report = ebr.compare(runs_with(lambda d: d["runs"][6].update(verification="failed")), SUITE)
        report["comparison"]["verdict"] = "win"
        report["comparison"]["claimed_token_saving_bp"] = report["comparison"]["observed_token_saving_bp"]
        self.assertTrue(ebr.check_report(report, SUITE))

    def test_check_report_rejects_inexact_total_and_hash_tamper(self):
        report = ebr.compare(RUNS, SUITE)
        forged = copy.deepcopy(report)
        forged["optimized"]["usage"]["total_tokens"] -= 1
        self.assertTrue(ebr.check_report(forged, SUITE))
        forged = copy.deepcopy(report)
        forged["report_sha256"] = "0" * 64
        self.assertTrue(ebr.check_report(forged, SUITE))

    def test_report_is_repeatable_and_order_independent(self):
        first = ebr.compare(RUNS, SUITE)
        shuffled = copy.deepcopy(RUNS)
        random.Random(3).shuffle(shuffled["runs"])
        second = ebr.compare(shuffled, SUITE)
        self.assertEqual(first, second)
        self.assertEqual(first["report_sha256"], second["report_sha256"])

    def test_report_includes_sample_size_rework_latency_and_limitations(self):
        report = ebr.compare(RUNS, SUITE)
        self.assertEqual(report["baseline"]["sample_size"], 6)
        self.assertEqual(report["comparison"]["rework_delta"], -1)
        self.assertEqual(report["comparison"]["duration_delta_ms"], -120000)
        self.assertTrue(report["limitations"])
        self.assertTrue(report["synthetic"])

    def test_chart_data_aligned_and_sorted(self):
        chart = ebr.compare(RUNS, SUITE)["chart_data"]
        self.assertEqual(chart["x"], sorted(chart["x"]))
        for series in chart["series"]:
            self.assertEqual(len(series["baseline"]), len(chart["x"]))
            self.assertEqual(len(series["optimized"]), len(chart["x"]))

    def test_suite_validation_rejects_bad_suites(self):
        for mutate in (
            lambda s: s["quality_gate"].update(min_mean_quality_milli=1001),
            lambda s: s["quality_gate"].update(min_mean_quality_milli=0, min_task_quality_milli=0, max_regression_milli=1000),
            lambda s: s["quality_gate"].update(min_task_quality_milli=0),
            lambda s: s["quality_gate"].update(max_regression_milli=201),
            lambda s: s["tasks"].append("not-an-object"),
            lambda s: s["tasks"].append(copy.deepcopy(s["tasks"][0])),
            lambda s: s["tasks"][0]["checks"][0].update(weight=0),
            lambda s: s.update(synthetic=False),
            lambda s: s.update(runs_per_task=0),
        ):
            with self.assertRaises(ebr.BenchmarkError):
                ebr.compare(RUNS, suite_with(mutate))

    def test_saving_math_edge_cases(self):
        self.assertEqual(ebr.saving_basis_points(1000, 750), 2500)
        self.assertEqual(ebr.saving_basis_points(3, 2), 3333)
        self.assertLess(ebr.saving_basis_points(100, 150), 0)
        with self.assertRaises(ebr.BenchmarkError):
            ebr.saving_basis_points(0, 0)

    def test_conversion_to_existing_efficiency_benchmark_schema(self):
        doc = ebr.to_efficiency_benchmark(RUNS, SUITE, "2026-12-06T09:00:00Z")
        check_schema("efficiency-benchmark", doc)
        self.assertEqual(doc["task_set"]["task_count"], len(SUITE["tasks"]))
        self.assertEqual(len(doc["baseline"]["runs"]), len(doc["optimized"]["runs"]))

    def test_schemas_validate_fixtures_and_report(self):
        check_schema("golden-task-suite", SUITE)
        check_schema("efficiency-benchmark-runs", RUNS)
        check_schema("efficiency-benchmark-report", ebr.compare(RUNS, SUITE))

    def test_no_network_or_model_modules_imported(self):
        for module in (ebr, scr):
            text = Path(module.__file__).read_text(encoding="utf-8")
            for banned in ("import socket", "import requests", "urllib", "http.client", "subprocess", "anthropic"):
                self.assertNotIn(banned, text)


def rehash(report):
    body = {k: v for k, v in report.items() if k != "report_sha256"}
    report["report_sha256"] = ebr.sha256_text(ebr.canonical(body))
    return report


class ReviewFixTests(unittest.TestCase):
    def test_check_report_rejects_rehashed_forged_saving(self):
        report = ebr.compare(RUNS, SUITE)
        report["comparison"]["observed_token_saving_bp"] = 9900
        report["comparison"]["claimed_token_saving_bp"] = 9900
        rehash(report)
        self.assertTrue(ebr.check_report(report, SUITE))

    def test_check_report_rejects_rehashed_vacuous_gate_win(self):
        def degrade(d):
            for r in d["runs"]:
                if r["arm"] == "optimized":
                    r["checks_passed"] = []
        report = ebr.compare(runs_with(degrade), SUITE)
        self.assertEqual(report["comparison"]["verdict"], "quality_gate_failed")
        report["quality_gate"] = {"min_mean_quality_milli": 0, "max_regression_milli": 1000, "min_task_quality_milli": 0}
        report["comparison"].update(verdict="win", gate_failures=[],
                                    claimed_token_saving_bp=report["comparison"]["observed_token_saving_bp"])
        rehash(report)
        errors = ebr.check_report(report, SUITE)
        self.assertTrue(any("quality_gate" in e or "win" in e for e in errors))

    def test_check_report_rejects_rehashed_inexact_totals_and_quality(self):
        report = ebr.compare(RUNS, SUITE)
        report["optimized"]["usage"]["total_tokens"] -= 1
        self.assertTrue(ebr.check_report(rehash(report), SUITE))
        report = ebr.compare(RUNS, SUITE)
        report["optimized"]["mean_quality_milli"] = 0
        self.assertTrue(ebr.check_report(rehash(report), SUITE))

    def test_check_report_rejects_malformed_report_without_raising(self):
        report = ebr.compare(RUNS, SUITE)
        del report["runs"]
        self.assertTrue(ebr.check_report(report, SUITE))
        self.assertTrue(ebr.check_report({"schema_version": "1.0.0", "runs": 5}, SUITE))

    def test_vacuous_gate_zero_one_thousand_zero_rejected(self):
        gate = {"min_mean_quality_milli": 0, "max_regression_milli": 1000, "min_task_quality_milli": 0}
        with self.assertRaises(ebr.BenchmarkError):
            ebr.compare(RUNS, suite_with(lambda s: s.update(quality_gate=gate)))

    def test_model_mismatch_is_not_attributable_and_not_a_win(self):
        doc = runs_with(lambda d: d["runs"][6].update(model_alias="sonnet"))
        report = ebr.compare(doc, SUITE)
        self.assertEqual(report["comparison"]["verdict"], "not_attributable")
        self.assertIsNone(report["comparison"]["claimed_token_saving_bp"])
        self.assertFalse(report["comparison"]["model_equivalent"])
        self.assertEqual(report["comparison"]["model_mismatch_tasks"], ["gt-bugfix-01"])
        self.assertEqual(ebr.check_report(report, SUITE), [])
        report["comparison"]["verdict"] = "win"
        report["comparison"]["claimed_token_saving_bp"] = report["comparison"]["observed_token_saving_bp"]
        self.assertTrue(ebr.check_report(rehash(report), SUITE))

    def test_equal_models_are_equivalent(self):
        self.assertTrue(ebr.compare(RUNS, SUITE)["comparison"]["model_equivalent"])

    def test_to_efficiency_benchmark_validates_runs_doc(self):
        for mutate in (lambda d: d.pop("configurations"), lambda d: d.pop("runs"),
                       lambda d: d["configurations"]["baseline"].pop("routing")):
            with self.assertRaises(ebr.BenchmarkError):
                ebr.to_efficiency_benchmark(runs_with(mutate), SUITE, "2026-12-06T09:00:00Z")

    def test_malformed_benchmark_input_raises_benchmark_error(self):
        for mutate in (
            lambda d: d["runs"][0].update(task_id=["x"]),
            lambda d: d["runs"][0].update(checks_passed=[["a"]]),
            lambda d: d["runs"][0].update(checks_passed="tests-pass"),
            lambda d: d["runs"].append("x"),
        ):
            with self.assertRaises(ebr.BenchmarkError):
                ebr.compare(runs_with(mutate), SUITE)
        for bad_suite in ("x", None, 5):
            with self.assertRaises(ebr.BenchmarkError):
                ebr.compare(RUNS, bad_suite)
        with self.assertRaises(ebr.BenchmarkError):
            ebr.compare(RUNS, suite_with(lambda s: s["tasks"][0]["checks"].append(7)))
        with self.assertRaises(ebr.BenchmarkError):
            ebr.compare(["not", "a", "dict"], SUITE)

    def test_main_catches_errors(self):
        import contextlib
        import io
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{not json", encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(ebr.main([str(path)]), 1)
                self.assertEqual(scr.main([str(path)]), 1)
            path.write_text(json.dumps({"request": 5, "candidates": 5}), encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(scr.main([str(path)]), 1)

    # ---- R21 ----

    def test_check_rejects_deleted_secret_and_quarantined_omissions_even_if_rehashed(self):
        result, candidates = route()
        result["omissions"] = [o for o in result["omissions"] if o["reason"] not in ("secret", "quarantined")]
        result["totals"] = scr._totals(len(candidates), result["included"], result["omissions"], 220)
        result["context_sha256"] = scr.context_hash(result)
        errors = scr.check_routing_result(result, candidates)
        self.assertTrue(any("exactly once" in e for e in errors))

    def test_check_rejects_wrong_candidate_count(self):
        result, candidates = route()
        self.assertTrue(any("candidates" in e for e in scr.check_routing_result(result, candidates[:-1])))

    def test_check_rejects_altered_reason_even_if_rehashed(self):
        result, candidates = route()
        for o in result["omissions"]:
            if o["reason"] == "out_of_scope":
                o["reason"] = "budget"
        result["totals"] = scr._totals(len(candidates), result["included"], result["omissions"], 220)
        result["context_sha256"] = scr.context_hash(result)
        self.assertTrue(scr.check_routing_result(result, candidates))

    def test_check_rejects_source_both_included_and_omitted(self):
        result, _ = route()
        omission = dict(result["omissions"][0], source_id=result["included"][0]["source_id"], reason="budget")
        result["omissions"].append(omission)
        self.assertTrue(any("both included and omitted" in e for e in scr.check_routing_result(result)))

    def test_check_enforces_redaction(self):
        result, candidates = route()
        raw = next(c["source_id"] for c in candidates if c["sensitivity"] == "secret")
        for o in result["omissions"]:
            if o["reason"] == "secret":
                o["source_id"] = raw
        result["context_sha256"] = scr.context_hash(result)
        self.assertTrue(any("hashed id" in e for e in scr.check_routing_result(result)))
        self.assertTrue(any("hashed id" in e for e in scr.check_routing_result(result, candidates)))

    def test_malformed_router_input_raises_routing_error(self):
        bad = copy.deepcopy(FIXTURE["candidates"])
        bad[0]["description"] = 5
        with self.assertRaises(scr.RoutingError):
            route(bad)
        with self.assertRaises(scr.RoutingError):
            route(allowed_scopes=[["global"]])
        with self.assertRaises(scr.RoutingError):
            route(allowed_scopes="global")
        with self.assertRaises(scr.RoutingError):
            scr.route_context(request(), "nope")
        with self.assertRaises(scr.RoutingError):
            scr.route_context(request(), ["nope"])
        with self.assertRaises(scr.RoutingError):
            scr.route_context("nope", [])

    def test_malformed_result_returns_errors_not_exceptions(self):
        result, candidates = route()
        for key, value in (("included", [5]), ("omissions", ["x"]), ("totals", 5), ("request", None),
                           ("compile_result", [])):
            broken = copy.deepcopy(result)
            broken[key] = value
            self.assertTrue(scr.check_routing_result(broken, candidates), key)
        self.assertTrue(scr.check_routing_result(result, [5]))
        self.assertTrue(scr.check_routing_result("x"))

    def test_duplicate_does_not_waste_top_k_slot(self):
        candidates = copy.deepcopy(FIXTURE["candidates"])
        for c in candidates:
            if c["source_id"] == "skill:alpha-deploy":
                c["priority"] = 10
        result, _ = route(candidates, top_k=4, budget_tokens=5000)
        ids = [i["source_id"] for i in result["included"]]
        self.assertIn("skill:alpha-deploy", ids)
        self.assertEqual(len(ids), 4)
        self.assertIn("file:alpha/review-guide-copy.md", omitted(result, "duplicate"))
        self.assertEqual(scr.check_routing_result(result, candidates), [])


if __name__ == "__main__":
    unittest.main()
