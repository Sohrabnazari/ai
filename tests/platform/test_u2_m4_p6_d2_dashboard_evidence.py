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


if __name__ == "__main__":
    unittest.main()
