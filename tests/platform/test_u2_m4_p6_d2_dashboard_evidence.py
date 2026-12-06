import copy, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import dashboard_metrics as dm  # noqa: E402
import offline_evidence as oe  # noqa: E402

try:
    import jsonschema
except ImportError:
    jsonschema = None

FX = ROOT / "tests/platform/fixtures"
T = "2026-12-06T00:00:00Z"


def load(name):
    return json.loads((FX / name).read_text())


def metric(doc, name):
    return next(m for m in doc["metrics"] if m["name"] == name)


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.data = load("dashboard-input.synthetic.json")

    def test_every_metric_has_timestamp_scope_formula_denominator(self):
        doc = dm.build_dashboard(self.data, T, {"project": "p1"})
        dm.validate_dashboard(doc)
        for m in doc["metrics"]:
            self.assertEqual(m["timestamp"], T)
            self.assertEqual(m["scope"]["project"], "p1")
            self.assertEqual(m["formula_version"], dm.FORMULA_VERSION)
            self.assertIn("description", m["denominator"])

    def test_validator_rejects_missing_fields(self):
        for field in dm.METRIC_FIELDS:
            doc = dm.build_dashboard(self.data, T)
            del doc["metrics"][0][field]
            with self.assertRaises(dm.MetricError, msg=field):
                dm.validate_dashboard(doc)
        doc = dm.build_dashboard(self.data, T)
        doc["metrics"][0]["denominator"] = {"value": 3}
        with self.assertRaises(dm.MetricError):
            dm.validate_dashboard(doc)

    def test_timestamp_is_required_input(self):
        with self.assertRaises(dm.MetricError):
            dm.build_dashboard(self.data, "")

    def test_progress_matches_derive_and_ignores_agent_percentage(self):
        doc = dm.build_dashboard(self.data, T, {"project": "p1"})
        # sizes: T1 2*1.0, T2 1*0.5, T3 0, T4 0, T5 blocked keeps implementation 1*0.5 => 3.0/7
        self.assertEqual(metric(doc, "progress.overall")["value"], round(100 * 3.0 / 7, 1))
        self.assertEqual(doc["agent_written_progress_ignored"], ["T1"])
        self.data["tasks"][0]["reported_percent"] = 0
        self.assertEqual(dm.build_dashboard(self.data, T, {"project": "p1"})["metrics"][0]["value"], metric(doc, "progress.overall")["value"])

    def test_failed_and_cancelled_stay_in_denominator(self):
        doc = dm.build_dashboard(self.data, T, {"project": "p1"})
        self.assertEqual(metric(doc, "progress.overall")["denominator"]["value"], 7)
        self.assertEqual(doc["failed_or_cancelled_in_denominator"], ["T3", "T4"])
        for t in self.data["tasks"]:
            if t["status"] in ("failed", "cancelled"):
                t["status"] = "done"
        self.assertGreater(dm.build_dashboard(self.data, T, {"project": "p1"})["metrics"][0]["value"], metric(doc, "progress.overall")["value"])

    def test_only_audited_scope_change_removes_from_denominator(self):
        self.data["scope_changes"] = [{"task_id": "T4", "reason": "dropped"}]
        self.assertEqual(metric(dm.build_dashboard(self.data, T, {"project": "p1"}), "progress.overall")["denominator"]["value"], 7)
        self.data["scope_changes"] = [{"task_id": "T4", "reason": "dropped", "approver": "u", "audit_ref": "a/9"}]
        self.assertEqual(metric(dm.build_dashboard(self.data, T, {"project": "p1"}), "progress.overall")["denominator"]["value"], 5)

    def test_done_without_gates_is_flagged(self):
        doc = dm.build_dashboard(self.data, T)
        self.assertEqual(metric(doc, "verification.health")["value"]["done_without_passing_gates"], ["T6"])

    def test_scope_filters(self):
        doc = dm.build_dashboard(self.data, T, {"project": "p1", "area": "ui"})
        self.assertEqual(metric(doc, "status.counts")["denominator"]["value"], 3)
        self.assertEqual(metric(doc, "progress.overall")["scope"], {"project": "p1", "area": "ui"})

    def test_cost_deduplicates_request_ids(self):
        self.assertEqual(metric(dm.build_dashboard(self.data, T), "cost.usd")["value"], 0.75)

    def test_deterministic_and_input_not_mutated(self):
        before = copy.deepcopy(self.data)
        a = json.dumps(dm.build_dashboard(self.data, T, {"project": "p1"}), sort_keys=True)
        shuffled = copy.deepcopy(self.data)
        shuffled["tasks"].reverse()
        b = json.dumps(dm.build_dashboard(shuffled, T, {"project": "p1"}), sort_keys=True)
        self.assertEqual(a, b)
        self.assertEqual(self.data, before)

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schema_accepts_output(self):
        schema = json.loads((ROOT / "schemas/dashboard-metrics.schema.json").read_text())
        jsonschema.validate(dm.build_dashboard(self.data, T), schema)


LIVE = {"status": "collected", "capture_ref": "captures/abc.json", "capture_sha256": "a" * 64, "captured_at": T}


class EvidenceTests(unittest.TestCase):
    def test_fixtures_valid_and_marked(self):
        for n in ("m4", "p6", "d2"):
            r = load(f"evidence-{n}.synthetic.json")
            oe.validate_report(r)
            self.assertEqual(r["marker"], "live evidence: not collected")

    def test_live_claim_without_capture_reference_rejected(self):
        for n in ("m4", "p6", "d2"):
            r = load(f"evidence-{n}.synthetic.json")
            r["live_evidence"] = {"status": "collected"}
            r["synthetic"] = False
            with self.assertRaises(oe.EvidenceError):
                oe.validate_report(r)

    def test_synthetic_cannot_claim_live(self):
        r = load("evidence-p6.synthetic.json")
        r["live_evidence"] = dict(LIVE)
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)

    def test_missing_marker_or_capture_ref_on_unlived_rejected(self):
        r = load("evidence-p6.synthetic.json")
        del r["marker"]
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)
        r = load("evidence-p6.synthetic.json")
        r["live_evidence"]["capture_ref"] = "x"
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)

    def test_results_need_live_evidence(self):
        r = load("evidence-p6.synthetic.json")
        r["session_checks"][0]["status"] = "passed"
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)
        r["live_evidence"], r["synthetic"] = dict(LIVE), False
        del r["marker"]
        oe.validate_report(r)

    def test_m4_plan_label_is_not_quota(self):
        r = load("evidence-m4.synthetic.json")
        r["sources"][1]["quota"]["remaining"] = 10
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)
        r = load("evidence-m4.synthetic.json")
        r["sources"][0]["quota"]["remaining"] = 10  # trusted kind but not live
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)

    def test_credential_like_keys_rejected(self):
        r = load("evidence-m4.synthetic.json")
        r["sources"][0]["api_key"] = "x"
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)

    def test_d2_requires_pin_and_matching_dsl_hash(self):
        r = load("evidence-d2.synthetic.json")
        r["dify_version"] = "latest"
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)
        r = load("evidence-d2.synthetic.json")
        r["workflows"][0]["dsl_sha256"] = "0" * 64
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)
        r = load("evidence-d2.synthetic.json")
        r["workflows"][0]["import_status"] = "imported"
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)
        r = load("evidence-d2.synthetic.json")
        r["workflows"][0]["dsl_path"] = "../../etc/passwd"
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)

    def test_adapters(self):
        self.assertEqual(oe.RecordedQuotaAdapter(load("evidence-m4.synthetic.json")).fetch()["kind"], "m4_quota_source")
        for live in (oe.OfficialQuotaAdapter().fetch, oe.LiveSessionCollector().collect, lambda: oe.LiveDifyRunner().run("x")):
            with self.assertRaises(oe.LiveEvidenceUnavailable):
                live()

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schema_accepts_fixtures_and_rejects_bare_live_claim(self):
        schema = json.loads((ROOT / "schemas/offline-evidence-report.schema.json").read_text())
        for n in ("m4", "p6", "d2"):
            r = load(f"evidence-{n}.synthetic.json")
            jsonschema.validate(r, schema)
            r["live_evidence"] = {"status": "collected"}
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(r, schema)


class ReviewFixTests(unittest.TestCase):
    def setUp(self):
        self.data = load("dashboard-input.synthetic.json")

    def bad(self, r):
        with self.assertRaises(oe.EvidenceError):
            oe.validate_report(r)

    def test_credential_keys_normalised_top_level_and_nested(self):
        for key in ("x-api-key", "api-key", "API Key", "passwd", "private_key", "bearer", "Authorization", "apikey"):
            r = load("evidence-m4.synthetic.json")
            r[key] = "x"
            self.bad(r)
            r = load("evidence-m4.synthetic.json")
            r["sources"][0][key] = "x"
            self.bad(r)

    def test_credential_shaped_values_rejected(self):
        for v in ("Bearer abc.def", "sk-abcdefghijkl", "A" * 40, "ab12" * 10):
            r = load("evidence-m4.synthetic.json")
            r["sources"][0]["note"] = v
            self.bad(r)

    def test_plan_label_cannot_carry_any_quota_field(self):
        for f in ("used", "limit", "percent_remaining", "reset_at"):
            r = load("evidence-m4.synthetic.json")
            r["sources"][1]["quota"][f] = 5
            self.bad(r)
            r = load("evidence-m4.synthetic.json")
            r["sources"][0]["quota"][f] = 5  # trusted kind, not live
            self.bad(r)

    def test_malformed_input_raises_evidence_error(self):
        r = load("evidence-m4.synthetic.json"); r["sources"][0]["quota"] = None; self.bad(r)
        r = load("evidence-m4.synthetic.json"); r["sources"] = ["x"]; self.bad(r)
        r = load("evidence-p6.synthetic.json"); r["session_checks"] = [3]; self.bad(r)
        r = load("evidence-d2.synthetic.json"); r["workflows"] = ["x"]; self.bad(r)
        r = load("evidence-d2.synthetic.json"); del r["workflows"][0]["dsl_path"]; self.bad(r)
        self.bad([])

    def test_non_json_dsl_and_main_exit_code(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            wd = d / "packs/dify-workflows/workflows"
            wd.mkdir(parents=True)
            f = wd / "x.dsl.json"
            f.write_text("not json")
            import hashlib
            r = load("evidence-d2.synthetic.json")
            r["workflows"] = [{"id": "x", "dsl_path": "packs/dify-workflows/workflows/x.dsl.json",
                               "dsl_sha256": hashlib.sha256(b"not json").hexdigest(), "import_status": "not_run"}]
            with self.assertRaises(oe.EvidenceError):
                oe.validate_report(r, d)
        bad = Path(tempfile.mkdtemp()) / "r.json"
        bad.write_text("{not json")
        self.assertEqual(oe.main([str(bad)]), 1)
        self.assertEqual(oe.main(["/nonexistent/r.json"]), 1)

    def test_d2_path_restriction_and_placeholder_pin(self):
        r = load("evidence-d2.synthetic.json")
        r["workflows"][0]["dsl_path"] = "docs/u2-dashboard-metrics-and-offline-evidence.md"
        self.bad(r)
        r = load("evidence-d2.synthetic.json")
        r["live_evidence"], r["synthetic"] = dict(LIVE), False
        del r["marker"]
        self.bad(r)  # placeholder 1.0.0 with collected status
        r["dify_version"] = "1.4.2"
        oe.validate_report(r)

    def test_scope_applies_to_executions_approvals_and_cost(self):
        self.data["executions"].append({"project": "p2", "area": "api", "state": "active", "provider": "codex", "control_mode": "auto"})
        self.data["approvals"].append({"project": "p2", "state": "pending", "risk": "low", "action_type": "x"})
        a = dm.build_dashboard(self.data, T, {"project": "p1"})
        self.assertEqual(metric(a, "cost.usd")["value"], 0.5)
        self.assertEqual(metric(a, "agent.activity")["denominator"]["value"], 1)
        self.assertEqual(metric(a, "approval.queue")["denominator"]["value"], 1)
        b = dm.build_dashboard(self.data, T, {"project": "p2", "area": "api"})
        self.assertEqual(metric(b, "cost.usd")["value"], 0)  # p2 usage has no area; not summed into an area scope
        self.assertEqual(metric(b, "agent.activity")["value"], {"codex/auto": 1})
        self.assertEqual(metric(b, "approval.queue")["denominator"]["value"], 0)

    def test_progress_does_not_credit_ungated_done(self):
        doc = dm.build_dashboard(self.data, T, {"project": "p2"})
        self.assertEqual(metric(doc, "progress.overall")["value"], 50.0)  # T6 done, no gates
        self.assertEqual(metric(doc, "progress.status_weighted")["value"], 100.0)
        self.assertEqual(metric(doc, "status.counts")["value"], {"done": 1})
        gated = dm.build_dashboard(self.data, T, {"project": "p1"})
        self.assertEqual(metric(gated, "progress.overall")["value"], round(100 * 3.0 / 7, 1))

    def test_cost_duplicate_ids_order_independent(self):
        self.data["usage_events"] = [{"provider_request_id": "r", "cost_usd": 0.2}, {"provider_request_id": "r", "cost_usd": 0.9}]
        a = metric(dm.build_dashboard(self.data, T), "cost.usd")["value"]
        self.data["usage_events"].reverse()
        b = metric(dm.build_dashboard(self.data, T), "cost.usd")["value"]
        self.assertEqual((a, b), (0.9, 0.9))


if __name__ == "__main__":
    unittest.main()
