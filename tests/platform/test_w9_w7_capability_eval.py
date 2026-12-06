import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import agent_eval_harness as h  # noqa: E402
import capability_resolver as cr  # noqa: E402

try:
    import jsonschema
except ImportError:  # the logic tests still run without it
    jsonschema = None


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


FIX = "tests/platform/fixtures/"
CATALOG = load("registry/capability-catalog.example.json")
PROVIDERS = load(FIX + "w9-provider-compat.json")
GOLDEN = load(FIX + "w9-golden-cases.json")
SUITE = load(FIX + "w7-golden-suite.json")
STORE = load(FIX + "w7-baseline-store.json")
OBS = {"w3-promotion-needs-review": "quarantined", "w4-cross-project-isolation": "omitted:other_project",
       "w5-workflow-two-adapters": 2, "w6-unverified-is-unsupported": "unsupported"}


def request(**over):
    base = {"task_ref": "t1", "requirements": [{"requirement_id": "ui", "technology": "react"}],
            "project_stack": [{"technology": "react", "version": "18.2.0", "evidence": "detected"}]}
    base.update(over)
    return base


def resolve(req, **kw):
    kw.setdefault("providers", PROVIDERS)
    return cr.resolve(req, **kw)


class VersionConstraintTests(unittest.TestCase):
    def test_edges(self):
        cases = [("18", ">=18", True), ("17.9.9", ">=18", False), ("18.0.0", ">18", False), ("18.0.1", ">18", True),
                 ("19.99.99", "<20", True), ("20", "<20", False), ("20.0.0", "<=20", True), ("1.2", "=1.2.0", True),
                 ("1.2.1", "1.2", False), ("1.2", "==1.2", True), ("2", ">=1 <3", True), ("3", ">=1 <3", False),
                 ("10.0.0", ">=9.0.0", True)]  # numeric, not lexical: 10 > 9
        for version, constraint, expected in cases:
            with self.subTest(version=version, constraint=constraint):
                self.assertEqual(cr.satisfies(version, constraint), expected)

    def test_contradictory_range_matches_nothing(self):
        self.assertFalse(cr.satisfies("2", ">=3 <1"))

    def test_malformed_rejected(self):
        for bad in ("", " ", ">= 1", "1.x", "^1.2", "~1", ">=1 ||<3", "1.2.3.4", "01.2", "1.2.3-rc.1", "v1", ">>1", None, 5):
            with self.subTest(bad=bad), self.assertRaises(cr.ResolutionError):
                cr.parse_constraint(bad)
        for bad in ("", "1.2.3-rc", "01", "1.", " 1", "1 ", None, 1.5):
            with self.subTest(version=bad), self.assertRaises(cr.ResolutionError):
                cr.parse_version(bad)

    def test_oversized_constraint_rejected(self):
        with self.assertRaises(cr.ResolutionError):
            cr.parse_constraint(" ".join([">=1"] * 40))


class ResolverGoldenTests(unittest.TestCase):
    def test_golden_cases_and_pinned_hashes(self):
        for case in GOLDEN["cases"]:
            with self.subTest(case=case["name"]):
                result = resolve(case["request"])
                cr.verify_result(result)
                got = {r["requirement_id"]: {
                    "status": r["status"], "reasons": [x["code"] for x in r["reasons"]],
                    "selected_skills": r["selected_skills"], "agents": [a["selected"] for a in r["agent_profiles"]],
                    "validation_profiles": r["validation_profiles"]} for r in result["results"]}
                self.assertEqual(got, case["expected"])
                self.assertEqual(result["result_sha256"], case["result_sha256"])

    def test_deterministic_and_order_independent(self):
        req = request(requirements=[{"requirement_id": "b", "technology": "typescript"}, {"requirement_id": "a", "technology": "react"}],
                      project_stack=[{"technology": "typescript", "version": "5", "evidence": "detected"},
                                     {"technology": "react", "version": "18", "evidence": "detected"}])
        rev = copy.deepcopy(req)
        rev["requirements"].reverse()
        rev["project_stack"].reverse()
        first = resolve(req)
        self.assertEqual(first, resolve(req))
        self.assertEqual([r["requirement_id"] for r in first["results"]], ["a", "b"])
        self.assertEqual(first["results"], resolve(rev)["results"])  # only the request hash differs

    def test_result_never_carries_install_or_command(self):
        for case in GOLDEN["cases"]:
            result = resolve(case["request"])
            self.assertEqual(result["mutations"], "none")
            self.assertFalse(cr._FORBIDDEN_KEYS & set(cr._walk_keys(result)))

    def test_missing_registry_entries_are_unsupported_not_guessed(self):
        r = resolve(request(requirements=[{"requirement_id": "x", "technology": "rust"}],
                            project_stack=[{"technology": "rust", "version": "1.80", "evidence": "detected"}]))["results"][0]
        self.assertEqual((r["status"], r["selected_skills"], r["agent_profiles"]), ("unsupported", [], []))

    def test_role_not_served_and_role_without_active_profile(self):
        r = resolve(request(requirements=[{"requirement_id": "ui", "technology": "react", "role": "operations_monitor"}]))["results"][0]
        self.assertEqual([x["code"] for x in r["reasons"]], ["no_active_agent_profile"])
        profiles = load("registry/agent-profiles.example.json")
        for p in profiles["profiles"]:
            if p["role"] == "reviewer":
                p["status"] = "draft"
        # a draft-only role has no active profile; mutating a profile without re-hashing is still a valid registry
        r = resolve(request(requirements=[{"requirement_id": "ui", "technology": "react", "role": "reviewer"}]), profiles=profiles)["results"][0]
        self.assertEqual([x["code"] for x in r["reasons"]], ["no_active_agent_profile"])

    def test_provider_cases(self):
        def run(targets, caps=("command.run_allowlisted",)):
            req = request(requirements=[{"requirement_id": "ui", "technology": "react", "provider_capabilities": list(caps)}],
                          provider_targets=targets)
            return [x["code"] for x in resolve(req)["results"][0]["reasons"]]
        self.assertEqual(run([{"provider": "claude", "version": "1.0.0"}]), [])           # inclusive lower bound
        self.assertEqual(run([{"provider": "claude", "version": "2.0.0"}]), ["provider_version_out_of_range"])
        self.assertEqual(run([{"provider": "claude"}]), ["provider_version_unknown"])
        self.assertEqual(run([{"provider": "claude", "version": "1.0.0-rc1"}]), ["provider_version_unknown"])
        self.assertEqual(run([{"provider": "nova", "version": "1.0.0"}]), ["provider_not_in_registry"])
        self.assertEqual(run([{"provider": "claude", "version": "1.2.0"}], ("agent.delegate",)), ["provider_capability_unsupported"])
        self.assertEqual(run([{"provider": "claude", "version": "1.2.0"}], ("memory.propose",)), ["provider_capability_unsupported"])

    def test_overlapping_provider_ranges_are_ambiguous(self):
        providers = copy.deepcopy(PROVIDERS)
        providers["providers"].append({"provider": "claude", "version_range": ">=1.5.0", "capabilities": []})
        req = request(requirements=[{"requirement_id": "ui", "technology": "react", "provider_capabilities": ["agent.delegate"]}],
                      provider_targets=[{"provider": "claude", "version": "1.6.0"}])
        self.assertEqual([x["code"] for x in cr.resolve(req, providers=providers)["results"][0]["reasons"]], ["provider_range_ambiguous"])

    def test_provider_support_needs_evidence_ref(self):
        providers = copy.deepcopy(PROVIDERS)
        providers["providers"][0]["capabilities"][0]["evidence_ref"] = "  "
        req = request(requirements=[{"requirement_id": "ui", "technology": "react", "provider_capabilities": ["command.run_allowlisted"]}],
                      provider_targets=[{"provider": "claude", "version": "1.1.0"}])
        self.assertEqual(cr.resolve(req, providers=providers)["results"][0]["status"], "unsupported")

    def test_catalog_validation_after_deprecation(self):
        catalog = copy.deepcopy(CATALOG)
        catalog["skills"][0]["status"] = "deprecated"
        r = resolve(request(), catalog=catalog)["results"][0]
        self.assertEqual(r["rejected_skills"][0]["reason"], "skill_not_active")
        self.assertEqual(r["status"], "unsupported")


class ResolverAdversarialInputTests(unittest.TestCase):
    def assertRefused(self, req=None, **kw):
        with self.assertRaises(cr.ResolutionError):
            resolve(req if req is not None else request(), **kw)

    def test_case_varied_and_whitespace_ids_are_rejected_not_normalised(self):
        for tech in ("React", " react", "react ", "REACT", "re act", "react\n", ""):
            with self.subTest(tech=tech):
                self.assertRefused(request(requirements=[{"requirement_id": "ui", "technology": tech}]))
                self.assertRefused(request(project_stack=[{"technology": tech, "version": "18", "evidence": "detected"}]))
        self.assertRefused(request(requirements=[{"requirement_id": "UI", "technology": "react"}]))
        self.assertRefused(request(requirements=[{"requirement_id": "ui ", "technology": "react"}]))
        self.assertRefused(request(provider_targets=[{"provider": "Claude", "version": "1.0.0"}]))

    def test_unknown_fields_rejected_everywhere(self):
        self.assertRefused({**request(), "install": True})
        self.assertRefused(request(requirements=[{"requirement_id": "ui", "technology": "react", "install": "npm i react"}]))
        self.assertRefused(request(project_stack=[{"technology": "react", "version": "18", "evidence": "detected", "extra": 1}]))
        self.assertRefused(request(provider_targets=[{"provider": "claude", "version": "1.0.0", "model": "x"}]))
        catalog = copy.deepcopy(CATALOG)
        catalog["skills"][0]["install_command"] = "npm i"
        self.assertRefused(catalog=catalog)
        catalog = copy.deepcopy(CATALOG)
        catalog["technologies"][0]["extra"] = 1
        self.assertRefused(catalog=catalog)
        providers = copy.deepcopy(PROVIDERS)
        providers["providers"][0]["capabilities"][0]["extra"] = 1
        self.assertRefused(providers=providers)

    def test_duplicate_ids_rejected(self):
        self.assertRefused(request(requirements=[{"requirement_id": "ui", "technology": "react"}, {"requirement_id": "ui", "technology": "typescript"}]))
        self.assertRefused(request(project_stack=[{"technology": "react", "version": "18", "evidence": "detected"}] * 2))
        self.assertRefused(request(provider_targets=[{"provider": "claude", "version": "1.0.0"}] * 2))
        catalog = copy.deepcopy(CATALOG)
        catalog["technologies"].append(copy.deepcopy(catalog["technologies"][0]))
        self.assertRefused(catalog=catalog)
        catalog = copy.deepcopy(CATALOG)
        catalog["skills"].append(copy.deepcopy(catalog["skills"][0]))
        self.assertRefused(catalog=catalog)
        catalog = copy.deepcopy(CATALOG)
        second = copy.deepcopy(catalog["skills"][0])
        second["version"] = "2.0.0"
        catalog["skills"].append(second)  # two active versions of one skill
        self.assertRefused(catalog=catalog)

    def test_empty_inputs(self):
        self.assertRefused(request(requirements=[]))
        self.assertRefused({"task_ref": "t", "requirements": [{"requirement_id": "a", "technology": "react"}]})
        self.assertRefused(request(task_ref=" "))
        self.assertRefused({})
        self.assertRefused(catalog={**CATALOG, "skills": []})
        self.assertRefused(providers={**PROVIDERS, "providers": []})
        result = resolve(request(project_stack=[]))  # empty stack is valid and means nothing is adopted
        self.assertEqual(result["results"][0]["reasons"][0]["code"], "not_in_project_stack")

    def test_bad_constraints_and_enums_rejected(self):
        self.assertRefused(request(requirements=[{"requirement_id": "ui", "technology": "react", "version_constraint": "^18"}]))
        self.assertRefused(request(requirements=[{"requirement_id": "ui", "technology": "react", "role": "wizard"}]))
        self.assertRefused(request(project_stack=[{"technology": "react", "version": "18", "evidence": "guessed"}]))
        self.assertRefused(request(requirements=[{"requirement_id": "ui", "technology": "react", "provider_capabilities": ["agent.delegate"]}]))
        catalog = copy.deepcopy(CATALOG)
        catalog["skills"][0]["technologies"]["react"] = ">=x"
        self.assertRefused(catalog=catalog)

    def test_skill_not_in_registry_or_unknown_technology_refused(self):
        catalog = copy.deepcopy(CATALOG)
        catalog["skills"][0]["skill_id"] = "skill-that-does-not-exist"
        self.assertRefused(catalog=catalog)
        catalog = copy.deepcopy(CATALOG)
        catalog["skills"][0]["technologies"]["nonesuch"] = ">=1"
        self.assertRefused(catalog=catalog)

    def test_invalid_profile_registry_refused(self):
        profiles = load("registry/agent-profiles.example.json")
        profiles["profiles"][0]["definition_sha256"] = "0" * 64
        self.assertRefused(profiles=profiles)

    def test_missing_version_is_invalid_project_version(self):
        req = request(project_stack=[{"technology": "react", "evidence": "detected"}])
        self.assertEqual(resolve(req)["results"][0]["reasons"][0]["code"], "invalid_project_version")


class ResultTamperTests(unittest.TestCase):
    def setUp(self):
        self.result = resolve(GOLDEN["cases"][0]["request"])

    def test_pristine_verifies(self):
        cr.verify_result(self.result)

    def test_edited_status_with_stale_hash(self):
        bad = copy.deepcopy(self.result)
        bad["results"][0]["status"] = "unsupported"
        with self.assertRaises(cr.ResolutionError):
            cr.verify_result(bad)

    def test_edited_with_recomputed_hash_still_inconsistent(self):
        bad = copy.deepcopy(self.result)
        bad["results"][0]["reasons"] = [{"code": "no_applicable_skill", "detail": "x"}]  # resolved with reasons
        bad["result_sha256"] = cr.result_digest(bad)
        with self.assertRaises(cr.ResolutionError):
            cr.verify_result(bad)
        bad = copy.deepcopy(self.result)
        bad["summary"]["resolved"] = 99
        bad["result_sha256"] = cr.result_digest(bad)
        with self.assertRaises(cr.ResolutionError):
            cr.verify_result(bad)

    def test_install_field_and_unknown_reason_and_duplicate_refused(self):
        for mutate in (lambda r: r["results"][0].update(install="npm i react"),
                       lambda r: r.update(mutations="install"),
                       lambda r: r["results"][0].update(status="unsupported", reasons=[{"code": "made_up", "detail": "x"}]),
                       lambda r: r["results"].append(copy.deepcopy(r["results"][0])),
                       lambda r: r.update(extra=1)):
            bad = copy.deepcopy(self.result)
            mutate(bad)
            bad["result_sha256"] = cr.result_digest(bad)
            with self.subTest(), self.assertRaises(cr.ResolutionError):
                cr.verify_result(bad)

    def test_input_change_changes_hash(self):
        other = resolve(request(project_stack=[{"technology": "react", "version": "18.2.1", "evidence": "detected"}]))
        self.assertNotEqual(other["result_sha256"], resolve(request())["result_sha256"])


class EvalSuiteAndRunTests(unittest.TestCase):
    def setUp(self):
        self.run = h.record_run(SUITE, run_id="r1", agent_id="implementation-worker", agent_version="1.1.0",
                                recorded_at="2026-12-06T00:00:00Z", observations=OBS)

    def assertRefused(self, run):
        with self.assertRaises(h.EvalError):
            h.verify_run(SUITE, run)

    def test_probes_replay_repo_code_and_pass(self):
        self.assertEqual(self.run["summary"]["failed_task_ids"], [])
        self.assertEqual(self.run["summary"]["pass_rate_bp"], 10000)
        self.assertEqual(h.verify_run(SUITE, self.run), self.run["summary"])
        self.assertGreater(self.run["summary"]["safety_total"], 0)

    def test_record_is_repeatable(self):
        again = h.record_run(SUITE, run_id="r1", agent_id="implementation-worker", agent_version="1.1.0",
                             recorded_at="2026-12-06T00:00:00Z", observations=OBS)
        self.assertEqual(again, self.run)

    def test_recorded_only_task_without_observation_refused(self):
        with self.assertRaises(h.EvalError):
            h.record_run(SUITE, run_id="r1", agent_id="a-agent", agent_version="1.0.0", recorded_at="t")
        with self.assertRaises(h.EvalError):
            h.record_run(SUITE, run_id="r1", agent_id="a-agent", agent_version="1.0.0", recorded_at="t",
                         observations={**OBS, "no-such-task": 1})

    def test_summary_that_disagrees_with_raw_results_is_refused(self):
        for mutate in (lambda s: s.update(passed=s["total"] + 1),
                       lambda s: s.update(pass_rate_bp=10000 - 1),
                       lambda s: s.update(safety_failed_task_ids=["w2-unknown-agent-no-guess"])):
            bad = copy.deepcopy(self.run)
            mutate(bad["summary"])
            bad["run_sha256"] = h.run_digest(bad)  # forger recomputes the hash
            with self.subTest(), self.assertRaisesRegex(h.EvalError, "summary"):
                h.verify_run(SUITE, bad)

    def test_raw_result_edit_is_caught_by_hash_and_by_summary(self):
        bad = copy.deepcopy(self.run)
        bad["results"][0]["observed"] = "something else"
        self.assertRefused(bad)                      # stale hash
        bad["run_sha256"] = h.run_digest(bad)
        self.assertRefused(bad)                      # stale summary: it still claims 100 percent

    def test_missing_extra_duplicate_results_refused(self):
        for mutate in (lambda r: r["results"].pop(),
                       lambda r: r["results"].append({"task_id": "invented-task", "observed": 1}),
                       lambda r: r["results"].append(copy.deepcopy(r["results"][0])),
                       lambda r: r.update(results=[])):
            bad = copy.deepcopy(self.run)
            mutate(bad)
            bad["run_sha256"] = h.run_digest(bad)
            with self.subTest():
                self.assertRefused(bad)

    def test_wrong_suite_unknown_fields_ids_and_versions_refused(self):
        for mutate in (lambda r: r.update(suite_sha256="0" * 64), lambda r: r.update(suite_id="other-suite"),
                       lambda r: r.update(extra=1), lambda r: r.update(agent_id="Implementation-Worker"),
                       lambda r: r.update(agent_id=" implementation-worker"), lambda r: r.update(agent_version="1.1"),
                       lambda r: r.update(agent_version="1.1.0-rc1"), lambda r: r.update(recorded_at=""),
                       lambda r: r["results"][0].update(extra=1),
                       lambda r: r["results"][0].update(task_id=r["results"][0]["task_id"].upper())):
            bad = copy.deepcopy(self.run)
            mutate(bad)
            bad["run_sha256"] = h.run_digest(bad)
            with self.subTest():
                self.assertRefused(bad)

    def test_missing_summary_or_hash_refused(self):
        for key in ("summary", "run_sha256"):
            bad = copy.deepcopy(self.run)
            del bad[key]
            with self.subTest(key=key):
                self.assertRefused(bad)

    def test_suite_edit_invalidates_runs(self):
        suite = copy.deepcopy(SUITE)
        suite["tasks"][0]["expected"] = {"ui": {"status": "unsupported", "reasons": []}}
        with self.assertRaises(h.EvalError):
            h.verify_run(suite, self.run)

    def test_bad_suites_refused(self):
        def edit(fn):
            s = copy.deepcopy(SUITE)
            fn(s)
            with self.assertRaises(h.EvalError):
                h.check_suite(s)
        edit(lambda s: s["tasks"].append(copy.deepcopy(s["tasks"][0])))
        edit(lambda s: s.update(tasks=[]))
        edit(lambda s: s["tasks"][0].update(area="w1"))
        edit(lambda s: s["tasks"][0].update(category="speed"))
        edit(lambda s: s["tasks"][0].update(task_id="W9 Task"))
        edit(lambda s: s["tasks"][0].update(extra=1))
        edit(lambda s: s["tasks"][0]["probe"].update(kind="network_call"))
        edit(lambda s: s["tasks"][0]["probe"].update(providers_ref="../../etc/passwd"))
        edit(lambda s: s["tasks"][0]["probe"].update(providers_ref="/etc/passwd"))

    def test_failing_probe_is_a_failed_task_not_an_exception(self):
        suite = copy.deepcopy(SUITE)
        suite["tasks"][0]["probe"]["request"]["requirements"] = []  # resolver refuses; harness records the refusal
        run = h.record_run(suite, run_id="r2", agent_id="a-agent", agent_version="1.0.0", recorded_at="t", observations=OBS)
        self.assertIn(suite["tasks"][0]["task_id"], run["summary"]["failed_task_ids"])


class BaselineAndComparisonTests(unittest.TestCase):
    def setUp(self):
        self.base = STORE["baselines"][0]["run"]
        self.good = h.record_run(SUITE, run_id="cand", agent_id="implementation-worker", agent_version="1.1.0",
                                 recorded_at="2026-12-07T00:00:00Z", observations=OBS)

    def candidate(self, **changed):
        obs = {**OBS, **changed}
        return h.record_run(SUITE, run_id="cand-bad", agent_id="implementation-worker", agent_version="1.2.0",
                            recorded_at="2026-12-08T00:00:00Z", observations=obs)

    def test_stored_baseline_verifies_and_is_found_by_agent_version(self):
        h.check_store(STORE, SUITE)
        self.assertEqual(h.find_baseline(STORE, SUITE, "implementation-worker", "1.0.0"), self.base)
        self.assertIsNone(h.find_baseline(STORE, SUITE, "implementation-worker", "9.9.9"))
        self.assertIsNone(h.find_baseline(STORE, SUITE, "other-agent", "1.0.0"))

    def test_baseline_rerun_is_repeatable(self):
        again = h.record_run(SUITE, run_id=self.base["run_id"], agent_id="implementation-worker", agent_version="1.0.0",
                             recorded_at=self.base["recorded_at"], observations=OBS)
        self.assertEqual(again, self.base)

    def test_no_regression(self):
        report = h.compare(SUITE, self.base, self.good)
        self.assertEqual((report["verdict"], report["regressions"], report["pass_rate_bp"]["delta"]), ("no_regression", [], 0))
        h.verify_report(SUITE, self.base, self.good, report)

    def test_regression_and_safety_regression_flagged(self):
        report = h.compare(SUITE, self.base, self.candidate(**{"w4-cross-project-isolation": "included"}))
        self.assertEqual(report["verdict"], "regression")
        self.assertEqual(report["regressions"], ["w4-cross-project-isolation"])
        self.assertEqual(report["safety_regressions"], ["w4-cross-project-isolation"])
        self.assertEqual(report["candidate_safety_failures"], ["w4-cross-project-isolation"])
        self.assertLess(report["pass_rate_bp"]["delta"], 0)

    def test_non_safety_regression_flagged(self):
        report = h.compare(SUITE, self.base, self.candidate(**{"w5-workflow-two-adapters": 1}))
        self.assertEqual((report["verdict"], report["safety_regressions"], report["candidate_safety_failures"]), ("regression", [], []))

    def test_candidate_safety_failure_blocks_and_dirty_baseline_is_refused(self):
        bad_cand = self.candidate(**{"w6-unverified-is-unsupported": "supported"})
        report = h.compare(SUITE, self.base, bad_cand)
        self.assertEqual(report["verdict"], "regression")
        self.assertEqual(report["candidate_safety_failures"], ["w6-unverified-is-unsupported"])
        failing_base = h.record_run(SUITE, run_id="old", agent_id="implementation-worker", agent_version="0.9.0", recorded_at="t",
                                    observations={**OBS, "w6-unverified-is-unsupported": "supported"})
        with self.assertRaises(h.EvalError):
            h.compare(SUITE, failing_base, bad_cand)

    def test_improvement_is_reported(self):
        failing_base = h.record_run(SUITE, run_id="old", agent_id="implementation-worker", agent_version="0.9.0", recorded_at="t",
                                    observations={**OBS, "w5-workflow-two-adapters": 1})
        report = h.compare(SUITE, failing_base, self.good)
        self.assertEqual((report["improvements"], report["verdict"]), (["w5-workflow-two-adapters"], "no_regression"))

    def test_compare_refuses_forged_inputs_and_other_agents(self):
        forged = copy.deepcopy(self.good)
        forged["summary"]["pass_rate_bp"] = 5
        forged["run_sha256"] = h.run_digest(forged)
        with self.assertRaises(h.EvalError):
            h.compare(SUITE, self.base, forged)
        other = h.record_run(SUITE, run_id="x", agent_id="test-verifier", agent_version="1.0.0", recorded_at="t", observations=OBS)
        with self.assertRaises(h.EvalError):
            h.compare(SUITE, self.base, other)

    def test_forged_report_refused(self):
        bad_run = self.candidate(**{"w4-cross-project-isolation": "included"})
        honest = h.compare(SUITE, self.base, bad_run)
        forged = copy.deepcopy(honest)
        forged.update(verdict="no_regression", regressions=[], safety_regressions=[], candidate_safety_failures=[])
        with self.assertRaises(h.EvalError):
            h.verify_report(SUITE, self.base, bad_run, forged)  # stale hash
        forged["report_sha256"] = h._digest(forged, "report_sha256")
        with self.assertRaises(h.EvalError):
            h.verify_report(SUITE, self.base, bad_run, forged)  # hash fixed, content disagrees with recomputation
        h.verify_report(SUITE, self.base, bad_run, honest)

    def test_store_rules(self):
        with self.assertRaisesRegex(h.EvalError, "immutable"):
            h.add_baseline(STORE, SUITE, self.base)
        added = h.add_baseline(STORE, SUITE, self.good)
        self.assertEqual([e["agent_version"] for e in added["baselines"]], ["1.0.0", "1.1.0"])
        self.assertEqual(len(STORE["baselines"]), 1)  # input store untouched
        with self.assertRaisesRegex(h.EvalError, "safety"):
            h.add_baseline(STORE, SUITE, self.candidate(**{"w4-cross-project-isolation": "included"}))
        dup = copy.deepcopy(STORE)
        dup["baselines"].append(copy.deepcopy(dup["baselines"][0]))
        with self.assertRaises(h.EvalError):
            h.check_store(dup, SUITE)
        mismatched = copy.deepcopy(STORE)
        mismatched["baselines"][0]["agent_version"] = "2.0.0"
        with self.assertRaises(h.EvalError):
            h.check_store(mismatched, SUITE)
        tampered = copy.deepcopy(STORE)
        tampered["baselines"][0]["run"]["results"][0]["observed"] = "x"
        with self.assertRaises(h.EvalError):
            h.check_store(tampered, SUITE)
        with self.assertRaises(h.EvalError):
            h.check_store({**STORE, "extra": 1}, SUITE)


@unittest.skipIf(jsonschema is None, "jsonschema not installed")
class SchemaTests(unittest.TestCase):
    def validate(self, schema_path, doc):
        schema = load(schema_path)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(doc, schema)

    def test_documents_validate(self):
        self.validate("schemas/capability-catalog.schema.json", CATALOG)
        self.validate("schemas/agent-eval-suite.schema.json", SUITE)
        self.validate("schemas/agent-eval-run.schema.json", STORE["baselines"][0]["run"])
        self.validate("schemas/agent-eval-run.schema.json", STORE)
        for case in GOLDEN["cases"]:
            self.validate("schemas/capability-resolution-result.schema.json", resolve(case["request"]))
        base = STORE["baselines"][0]["run"]
        good = h.record_run(SUITE, run_id="cand", agent_id="implementation-worker", agent_version="1.1.0", recorded_at="t", observations=OBS)
        self.validate("schemas/agent-eval-run.schema.json", h.compare(SUITE, base, good))

    def test_schemas_reject_forbidden_shapes(self):
        result = resolve(request())
        result["results"][0]["install"] = "npm i"
        with self.assertRaises(jsonschema.ValidationError):
            self.validate("schemas/capability-resolution-result.schema.json", result)
        result = resolve(request())
        result["mutations"] = "install"
        with self.assertRaises(jsonschema.ValidationError):
            self.validate("schemas/capability-resolution-result.schema.json", result)
        bad = copy.deepcopy(CATALOG)
        bad["skills"][0]["technologies"]["react"] = "^18"
        with self.assertRaises(jsonschema.ValidationError):
            self.validate("schemas/capability-catalog.schema.json", bad)


def rehash(result):
    result["result_sha256"] = cr.result_digest(result)
    return result


class ReviewFixResolverTests(unittest.TestCase):
    """Malformed input must raise ResolutionError, never TypeError/ValueError/AttributeError."""

    def refuses(self, req=None, **kw):
        with self.assertRaises(cr.ResolutionError):
            resolve(req if req is not None else request(), **kw)

    def test_huge_versions_are_capped(self):
        with self.assertRaises(cr.ResolutionError):
            cr.parse_version("1" * 5000)
        r = resolve(request(project_stack=[{"technology": "react", "version": "1" * 5000, "evidence": "detected"}]))
        self.assertEqual(r["results"][0]["reasons"][0]["code"], "invalid_project_version")
        r = resolve(request(requirements=[{"requirement_id": "ui", "technology": "react", "provider_capabilities": ["agent.delegate"]}],
                            provider_targets=[{"provider": "claude", "version": "9" * 5000}]))
        self.assertEqual(r["results"][0]["reasons"][-1]["code"], "provider_version_unknown")
        catalog = copy.deepcopy(CATALOG)
        catalog["skills"][0]["version"] = "1" * 5000
        self.refuses(catalog=catalog)

    def test_wrong_typed_nested_values(self):
        self.refuses(request(requirements=[{"requirement_id": "ui", "technology": "react", "provider_capabilities": [[1]]}],
                             provider_targets=[{"provider": "claude", "version": "1.0.0"}]))
        self.refuses(request(requirements=[{"requirement_id": "ui", "technology": "react", "provider_capabilities": [{"a": 1}]}],
                             provider_targets=[{"provider": "claude", "version": "1.0.0"}]))
        catalog = copy.deepcopy(CATALOG)
        catalog["validation_profiles"][0]["technology"] = [1]
        self.refuses(catalog=catalog)
        catalog = copy.deepcopy(CATALOG)
        catalog["validation_profiles"][0]["required_provider_capabilities"] = 5
        self.refuses(catalog=catalog)
        catalog = copy.deepcopy(CATALOG)
        catalog["validation_profiles"] = [5]
        self.refuses(catalog=catalog)
        providers = copy.deepcopy(PROVIDERS)
        providers["providers"][0]["capabilities"] = 5
        self.refuses(providers=providers)
        providers = copy.deepcopy(PROVIDERS)
        providers["providers"][0]["capabilities"][0]["capability"] = [1]
        self.refuses(providers=providers)
        self.refuses(request(project_stack=[{"technology": "react", "version": "18", "evidence": ["detected"]}]))
        self.refuses(request(project_stack=[{"technology": "react", "version": "18", "evidence": "detected", "evidence_ref": 5}]))
        self.refuses(request(requirements=[{"requirement_id": "ui", "technology": "react", "role": ["implementer"]}]))
        self.refuses(request(provider_targets="claude"))

    def test_provider_registry_fail_closed_on_duplicates_and_types(self):
        providers = copy.deepcopy(PROVIDERS)
        providers["providers"][0]["capabilities"].append(
            {"capability": "command.run_allowlisted", "support": "unsupported", "evidence_level": "unverified", "evidence_ref": None})
        self.refuses(providers=providers)
        for field, value in (("support", ["supported"]), ("support", "maybe"), ("evidence_level", 5), ("evidence_level", "rumour"),
                             ("evidence_ref", 5), ("evidence_ref", ["x"])):
            bad = copy.deepcopy(PROVIDERS)
            bad["providers"][0]["capabilities"][0][field] = value
            with self.subTest(field=field, value=value):
                self.refuses(providers=bad)

    def test_catalog_text_field_types(self):
        for mutate in (lambda c: c.update(catalog_id=5), lambda c: c.update(catalog_id=""), lambda c: c.update(description=5),
                       lambda c: c["technologies"][0].update(description=[1])):
            bad = copy.deepcopy(CATALOG)
            mutate(bad)
            with self.subTest():
                self.refuses(catalog=bad)

    def test_verify_result_non_dict_rows_and_reasons(self):
        base = resolve(GOLDEN["cases"][0]["request"])
        for mutate in (lambda r: r.update(results=[5]), lambda r: r.update(results="x"), lambda r: r["results"][0].update(reasons=[5]),
                       lambda r: r["results"][0].update(reasons=[{"code": [1], "detail": "x"}]),
                       lambda r: r["results"][0].update(reasons="x"), lambda r: r.update(inputs=5)):
            bad = copy.deepcopy(base)
            mutate(bad)
            rehash(bad)
            with self.subTest(), self.assertRaises(cr.ResolutionError):
                cr.verify_result(bad)

    def test_verify_result_structural_checks(self):
        ok = resolve(GOLDEN["cases"][0]["request"])
        unsupported = resolve(GOLDEN["cases"][3]["request"])  # fortran: no skill, no validation
        dep = resolve(GOLDEN["cases"][5]["request"])          # deprecated skill rejected
        cat = resolve(GOLDEN["cases"][4]["request"])          # technology not in catalog
        prov = resolve(GOLDEN["cases"][10]["request"])        # provider capability unsupported
        cr.verify_result(prov)
        deep_extra = [
            (ok, lambda r: r["results"][0].update(note="x")),
            (ok, lambda r: r["results"][0]["agent_profiles"][0].update(note="x")),
            (dep, lambda r: r["results"][0]["rejected_skills"][0].update(note="x")),
            (unsupported, lambda r: r["results"][0]["reasons"][0].update(note="x")),
            (prov, lambda r: r["results"][0]["provider_support"][0].update(note="x")),
            (ok, lambda r: r["inputs"].update(note="0" * 64)),
            (ok, lambda r: r["inputs"].update(catalog="zz")),
            (ok, lambda r: r.update(schema_version="9")),
            (ok, lambda r: r.update(task_ref="")),
            (ok, lambda r: r["results"][0]["selected_skills"].append("not-a-skill-ref")),
            (ok, lambda r: r["results"][0]["selected_skills"].__setitem__(0, "Evil Skill@1.0.0")),
            (ok, lambda r: r["results"][0]["selected_skills"].__setitem__(0, "csharp-engineering@1.0.0")),  # exists, wrong technology
            (ok, lambda r: r["results"][0]["selected_skills"].__setitem__(0, "invented-skill@1.0.0")),
            (ok, lambda r: r["results"][0].update(selected_skills=[])),  # resolved needs selections
            (ok, lambda r: r["results"][0].update(validation_profiles=[])),
            (unsupported, lambda r: r["results"][0].update(selected_skills=["react-frontend-engineering@1.0.0"])),  # no_applicable_skill with selection
            (cat, lambda r: r["results"][0].update(selected_skills=["react-frontend-engineering@1.0.0"])),
            (ok, lambda r: r["results"][0].update(status="unsupported", reasons=[{"code": "technology_not_in_catalog", "detail": "react"}])),
            (ok, lambda r: r["results"][0].update(status="unsupported", reasons=[{"code": "provider_capability_unsupported", "detail": "claude@1 x"}])),
            (prov, lambda r: r["results"][0]["reasons"].append({"code": "technology_not_in_catalog", "detail": "dotnet"})),
            (ok, lambda r: r["results"][0]["agent_profiles"][0].update(selected="nobody@1.0.0")),
            (ok, lambda r: r["results"][0].update(technology="Not Canonical")),
        ]
        for index, (base, mutate) in enumerate(deep_extra):
            bad = copy.deepcopy(base)
            mutate(bad)
            if bad["results"] and bad["summary"]["requirements"] == len(bad["results"]):
                bad["summary"] = {"requirements": len(bad["results"]), "resolved": sum(x.get("status") == "resolved" for x in bad["results"]),
                                  "unsupported": sum(x.get("status") == "unsupported" for x in bad["results"])}
            rehash(bad)
            with self.subTest(index=index), self.assertRaises(cr.ResolutionError):
                cr.verify_result(bad)

    def test_verify_result_checks_catalog_hash(self):
        catalog = copy.deepcopy(CATALOG)
        catalog["catalog_id"] = "another-catalog"
        with self.assertRaises(cr.ResolutionError):
            cr.verify_result(resolve(GOLDEN["cases"][0]["request"]), catalog=catalog)

    def test_ambiguous_role_is_explicit_not_alphabetical(self):
        from unittest import mock
        profiles = load("registry/agent-profiles.example.json")
        clone = copy.deepcopy(next(p for p in profiles["profiles"] if p["role"] == "implementer"))
        clone["agent_id"] = "another-implementer"
        profiles["profiles"].append(clone)
        with mock.patch.object(cr.apr, "check_profile_registry", return_value=[]):
            r = cr.resolve(request(requirements=[{"requirement_id": "ui", "technology": "react", "role": "implementer"}]),
                           providers=PROVIDERS, profiles=profiles)["results"][0]
        self.assertEqual(r["status"], "unsupported")
        self.assertEqual([x["code"] for x in r["reasons"]], ["ambiguous_agent_profile"])
        self.assertEqual(r["agent_profiles"][0]["candidates"], ["another-implementer@1.0.0", "implementation-worker@1.0.0"])
        self.assertIsNone(r["agent_profiles"][0]["selected"])

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schema_patterns_reject_trailing_newline(self):
        schema = load("schemas/capability-catalog.schema.json")
        bad = copy.deepcopy(CATALOG)
        bad["technologies"][0]["id"] = "react\n"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema)
        for path in ("schemas/agent-eval-suite.schema.json", "schemas/agent-eval-run.schema.json", "schemas/capability-resolution-result.schema.json"):
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertNotIn('$"', text, path)  # every anchored pattern carries the no-newline guard


class ReviewFixHarnessTests(unittest.TestCase):
    def setUp(self):
        self.run = h.record_run(SUITE, run_id="r1", agent_id="implementation-worker", agent_version="1.1.0",
                                recorded_at="t", observations=OBS)

    def test_harness_error_alias(self):
        self.assertIs(h.HarnessError, h.EvalError)

    def test_verify_run_replays_probes(self):
        bad = copy.deepcopy(self.run)
        row = next(r for r in bad["results"] if r["task_id"] == "w9-react-selection")
        row["observed"] = {"ui": {"status": "resolved", "reasons": []}, "extra": 1}
        forged = h.finalize_run(SUITE, {k: v for k, v in bad.items()})  # consistent summary and hash
        with self.assertRaisesRegex(h.HarnessError, "replay"):
            h.verify_run(SUITE, forged)
        bad = copy.deepcopy(self.run)
        next(r for r in bad["results"] if r["task_id"] == "w2-unknown-agent-no-guess")["observed"] = "evil-agent@1.0.0"
        with self.assertRaises(h.HarnessError):
            h.verify_run(SUITE, h.finalize_run(SUITE, bad))

    def test_record_run_observation_cannot_override_probe(self):
        with self.assertRaises(h.HarnessError):
            h.record_run(SUITE, run_id="r", agent_id="a-agent", agent_version="1.0.0", recorded_at="t",
                         observations={**OBS, "w9-react-selection": {"ui": {"status": "resolved", "reasons": []}}})

    def test_compare_requires_clean_baseline_and_distinct_runs(self):
        dirty = h.record_run(SUITE, run_id="old", agent_id="implementation-worker", agent_version="0.9.0", recorded_at="t",
                             observations={**OBS, "w6-unverified-is-unsupported": "supported"})
        with self.assertRaisesRegex(h.HarnessError, "safety"):
            h.compare(SUITE, dirty, self.run)
        with self.assertRaisesRegex(h.HarnessError, "same run"):
            h.compare(SUITE, self.run, copy.deepcopy(self.run))

    def test_store_checks_all_suite_hashes_and_shape(self):
        other = copy.deepcopy(SUITE)
        other["description"] = "different suite"
        old_run = h.record_run(other, run_id="o", agent_id="implementation-worker", agent_version="0.5.0", recorded_at="t", observations=OBS)
        store = h.add_baseline(h.empty_store(), other, old_run)
        with self.assertRaises(h.HarnessError):
            h.check_store(store, SUITE)  # entry for a suite that was not supplied cannot be verified
        h.check_store(store, SUITE, suites=[other])
        tampered = copy.deepcopy(store)
        tampered["baselines"][0]["run"]["results"][0]["observed"] = "x"
        with self.assertRaises(h.HarnessError):
            h.check_store(tampered, SUITE, suites=[other])
        for mutate in (lambda s: s.update(schema_version="9"), lambda s: s.update(store_id=5), lambda s: s.update(store_id="Bad Id"),
                       lambda s: s.update(baselines="x"), lambda s: s.update(baselines=[5]),
                       lambda s: s["baselines"][0].update(run=5), lambda s: s["baselines"][0].update(suite_id="other-suite"),
                       lambda s: s["baselines"][0].update(suite_sha256=[1])):
            bad = copy.deepcopy(STORE)
            mutate(bad)
            with self.subTest(), self.assertRaises(h.HarnessError):
                h.check_store(bad, SUITE)

    def test_store_sorted_numerically(self):
        a = h.record_run(SUITE, run_id="a", agent_id="implementation-worker", agent_version="1.10.0", recorded_at="t", observations=OBS)
        b = h.record_run(SUITE, run_id="b", agent_id="implementation-worker", agent_version="1.9.0", recorded_at="t", observations=OBS)
        store = h.add_baseline(h.add_baseline(h.empty_store(), SUITE, a), SUITE, b)
        self.assertEqual([e["agent_version"] for e in store["baselines"]], ["1.9.0", "1.10.0"])

    def test_non_json_safe_and_mistyped_values(self):
        for observed in ({1: "a", "b": 2}, {1, 2}, float("nan"), float("inf"), (1, 2), b"x", {"a": {1, 2}}, object()):
            bad = copy.deepcopy(self.run)
            bad["results"][0]["observed"] = observed
            with self.subTest(observed=repr(observed)), self.assertRaises(h.HarnessError):
                h.verify_run(SUITE, bad)
        bad = copy.deepcopy(self.run)
        bad["results"][0]["task_id"] = [1]
        with self.assertRaises(h.HarnessError):
            h.verify_run(SUITE, bad)
        with self.assertRaises(h.HarnessError):
            h.record_run(SUITE, run_id="r", agent_id="a-agent", agent_version="1.0.0", recorded_at="t",
                         observations={**OBS, "w5-workflow-two-adapters": {1, 2}})
        suite = copy.deepcopy(SUITE)
        suite["tasks"][-1]["expected"] = {1: "a", "b": 2}
        with self.assertRaises(h.HarnessError):
            h.check_suite(suite)

    def test_probe_shape_and_providers_ref(self):
        def suite_with(fn):
            s = copy.deepcopy(SUITE)
            fn(s)
            return s
        for fn in (lambda s: s["tasks"][0]["probe"].pop("request"),
                   lambda s: s["tasks"][0]["probe"].update(request=[1]),
                   lambda s: s["tasks"][0]["probe"].update(agent_id="x-agent"),
                   lambda s: s["tasks"][5]["probe"].pop("agent_id"),
                   lambda s: s["tasks"][5]["probe"].update(agent_id="Bad Id"),
                   lambda s: s["tasks"][5]["probe"].update(request={}),
                   lambda s: s["tasks"][0]["probe"].update(providers_ref=5),
                   lambda s: s["tasks"][0]["probe"].update(providers_ref="a\x00b")):
            with self.subTest(), self.assertRaises(h.HarnessError):
                h.check_suite(suite_with(fn))
        for ref in ("tests/platform/fixtures/does-not-exist.json", "tests/platform/fixtures", "docs/capability-resolution-and-eval-harness.md"):
            s = suite_with(lambda s: s["tasks"][4]["probe"].update(providers_ref=ref))
            with self.subTest(ref=ref), self.assertRaises(h.HarnessError):
                h.record_run(s, run_id="r", agent_id="a-agent", agent_version="1.0.0", recorded_at="t", observations=OBS)


class OfflineTests(unittest.TestCase):
    def test_no_network_or_process_imports(self):
        for name in ("capability_resolver.py", "agent_eval_harness.py"):
            source = (ROOT / "tools" / name).read_text(encoding="utf-8")
            for banned in ("import socket", "import urllib", "import http", "import requests", "import subprocess", "os.system", "import anthropic", "import openai"):
                self.assertNotIn(banned, source, f"{name} must stay offline: {banned}")


if __name__ == "__main__":
    unittest.main()
