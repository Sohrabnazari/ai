from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools import opportunity_inbox as inbox_mod  # noqa: E402
from tools import relationship_followup as rf  # noqa: E402
from tools import visibility_metrics as vm  # noqa: E402
from tools import weekly_planning as wp  # noqa: E402

try:
    import jsonschema
except ImportError:
    jsonschema = None

FIX = ROOT / "tests/platform/fixtures"
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


class SchemaTests(unittest.TestCase):
    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_fixtures_and_outputs_match_schemas(self):
        pairs = [("relationship-followup.schema.json", load("relationship-followup.synthetic.json")),
                 ("weekly-plan.schema.json", load("weekly-plan.synthetic.json")),
                 ("visibility-metrics-records.schema.json", load("visibility-metrics-records.synthetic.json")),
                 ("opportunity-inbox.schema.json", load("opportunity-inbox.synthetic.json")),
                 ("visibility-metrics-report.schema.json",
                  vm.compute_metrics(load("visibility-metrics-records.synthetic.json"), NOW)),
                 ("weekly-intelligence-report.schema.json",
                  inbox_mod.build_weekly_report(load("opportunity-inbox.synthetic.json"),
                                                load("visibility-metrics-records.synthetic.json"), "2026-12-07", NOW))]
        for name, instance in pairs:
            jsonschema.Draft202012Validator(schema(name)).validate(instance)

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schemas_reject_unknown_and_sent_keys(self):
        doc = load("relationship-followup.synthetic.json")
        doc["relationships"][0]["followups"][0]["state"] = "sent"
        self.assertFalse(jsonschema.Draft202012Validator(schema("relationship-followup.schema.json")).is_valid(doc))
        doc = load("weekly-plan.synthetic.json")
        doc["plan_items"][0]["extra"] = 1
        self.assertFalse(jsonschema.Draft202012Validator(schema("weekly-plan.schema.json")).is_valid(doc))


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("relationship-followup.synthetic.json")

    def effective(self, doc, now=NOW):
        return {f["followup_id"]: f for f in rf.evaluate_followups(doc, now)["followups"]}

    def test_fixture_valid_and_nothing_ready_without_approval(self):
        self.assertEqual(rf.validate_followups(self.doc), [])
        out = self.effective(self.doc)
        self.assertEqual(out["followup-001"]["effective_state"], "draft_awaiting_approval")
        self.assertFalse(rf.evaluate_followups(self.doc, NOW)["safety"]["sent"])

    def test_draft_refused_without_current_consent(self):
        with self.assertRaises(rf.FollowupError):
            rf.create_draft(self.doc, "synthetic-contact-002", "followup-new", "synthetic-author", "text", NOW)
        with self.assertRaises(rf.FollowupError):
            rf.create_draft(self.doc, "no-such-contact", "followup-new", "synthetic-author", "text", NOW)
        ok = rf.create_draft(self.doc, "synthetic-contact-001", "followup-new", "synthetic-author", "text", NOW)
        self.assertEqual(rf.validate_followups(ok), [])

    def test_withdrawn_consent_blocks_existing_followup(self):
        self.doc["relationships"][0]["consent"]["state"] = "withdrawn"
        out = self.effective(self.doc)
        self.assertEqual(out["followup-001"]["effective_state"], "blocked")
        with self.assertRaises(rf.FollowupError):
            rf.approve_followup(self.doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW)

    def test_stored_ready_state_is_not_trusted_after_withdrawal(self):
        approved = rf.approve_followup(self.doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW)
        ready = rf.mark_ready(approved, "synthetic-contact-001", "followup-001", NOW)
        self.assertEqual(self.effective(ready)["followup-001"]["effective_state"], "ready_for_human_send")
        ready["relationships"][0]["consent"]["state"] = "withdrawn"
        entry = self.effective(ready)["followup-001"]
        self.assertEqual(entry["effective_state"], "blocked")
        self.assertTrue(entry["stale_stored_state"])

    def test_consent_expiring_between_two_checks(self):
        before = NOW
        after = datetime(2026, 12, 6, 13, 0, 1, tzinfo=timezone.utc)
        approved = rf.approve_followup(self.doc, "synthetic-contact-003", "followup-003", "synthetic-reviewer", before)
        ready = rf.mark_ready(approved, "synthetic-contact-003", "followup-003", before)
        self.assertEqual(self.effective(ready, before)["followup-003"]["effective_state"], "ready_for_human_send")
        late = self.effective(ready, after)["followup-003"]
        self.assertEqual(late["effective_state"], "blocked")
        self.assertIn("expired", late["blocked_reason"])
        with self.assertRaises(rf.FollowupError):
            rf.mark_ready(approved, "synthetic-contact-003", "followup-003", after)
        exact = datetime(2026, 12, 6, 13, 0, tzinfo=timezone.utc)
        self.assertEqual(self.effective(ready, exact)["followup-003"]["effective_state"], "blocked")

    def test_approval_is_bound_to_hash(self):
        approved = rf.approve_followup(self.doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW)
        approved["relationships"][0]["followups"][0]["body"] = "Edited after approval."
        self.assertEqual(self.effective(approved)["followup-001"]["effective_state"], "draft_awaiting_approval")
        with self.assertRaises(rf.FollowupError):
            rf.mark_ready(approved, "synthetic-contact-001", "followup-001", NOW)

    def test_approval_expiry_and_future_and_author_self_approval(self):
        approved = rf.approve_followup(self.doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW)
        later = NOW + timedelta(days=8)
        self.assertEqual(self.effective(approved, later)["followup-001"]["effective_state"], "draft_awaiting_approval")
        self.assertEqual(self.effective(approved, NOW - timedelta(hours=1))["followup-001"]["effective_state"],
                         "draft_awaiting_approval")
        with self.assertRaises(rf.FollowupError):
            rf.approve_followup(self.doc, "synthetic-contact-001", "followup-001", "Synthetic.Author", NOW)

    def test_rejected_cannot_be_approved_or_ready(self):
        self.doc["relationships"][0]["followups"][0]["state"] = "rejected"
        with self.assertRaises(rf.FollowupError):
            rf.approve_followup(self.doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW)
        with self.assertRaises(rf.FollowupError):
            rf.mark_ready(self.doc, "synthetic-contact-001", "followup-001", NOW)

    def test_future_dated_consent_and_unknown_keys_and_sent_states(self):
        self.doc["relationships"][0]["consent"]["recorded_at"] = "2026-12-06T18:00:00Z"
        self.assertEqual(self.effective(self.doc)["followup-001"]["effective_state"], "blocked")
        for mutate in (
            lambda d: d["relationships"][0].update(phone="x"),
            lambda d: d["relationships"][0]["followups"][0].update(state="sent"),
            lambda d: d["relationships"][0]["followups"][0].update(state="published"),
            lambda d: d["relationships"][0]["followups"][0].update(delivery={"sent_at": "x"}),
            lambda d: d["relationships"][0]["followups"][0].update(approvals=[{"nested": {"state": "sent"}}]),
            lambda d: d.update(live_evidence=True),
            lambda d: d["relationships"][0].update(synthetic_person=False),
            lambda d: d["relationships"][0]["consent"].update(expires_at="2026-11-01T00:00:00Z"),
        ):
            doc = load("relationship-followup.synthetic.json")
            mutate(doc)
            self.assertTrue(rf.validate_followups(doc), msg=json.dumps(doc)[:120])
            with self.assertRaises(rf.FollowupError):
                rf.evaluate_followups(doc, NOW)

    def test_lookalike_contact_and_followup_ids(self):
        doc = copy.deepcopy(self.doc)
        doc["relationships"][1]["contact_ref"] = "Synthetic-Contact-001"
        self.assertTrue(rf.validate_followups(doc))
        doc = copy.deepcopy(self.doc)
        doc["relationships"][0]["followups"][0]["followup_id"] = "fоllowup-001"
        self.assertTrue(rf.validate_followups(doc))

    def test_naive_now_and_input_not_mutated(self):
        with self.assertRaises(rf.FollowupError):
            rf.evaluate_followups(self.doc, datetime(2026, 12, 6))
        before = copy.deepcopy(self.doc)
        rf.approve_followup(self.doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW)
        self.assertEqual(before, self.doc)


class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("weekly-plan.synthetic.json")

    def test_fixture_builds_with_provenance(self):
        plan = wp.build_weekly_plan(self.doc, NOW)
        item = plan["days"]["2026-12-09"][0]
        self.assertEqual(item["provenance"]["source_item_id"], "event-001")
        self.assertEqual(item["provenance"]["approved_by"], "synthetic-reviewer")
        self.assertFalse(plan["safety"]["sent"])

    def test_plan_item_without_approved_source_is_refused(self):
        with self.assertRaises(wp.PlanningError):
            wp.add_plan_item(self.doc, "plan-003", "event-pending", "2026-12-10", "Attend", NOW)
        self.doc["source_items"][0].pop("human_approval")
        self.assertTrue(wp.validate_plan(self.doc, NOW))

    def test_plan_item_with_unknown_or_lookalike_source(self):
        for ref in ("event-404", "Event-001", "event‐001", "event-001 ", None, 7):
            with self.assertRaises(wp.PlanningError, msg=repr(ref)):
                wp.add_plan_item(self.doc, "plan-003", ref, "2026-12-10", "Attend", NOW)

    def test_approval_variants_refused(self):
        for patch in ({"state": "rejected"}, {"required": False}, {"approved_by": "Not Canonical"},
                      {"approved_at": "2026-12-20T09:00:00Z"}, {"approved_at": "2026-12-01"}):
            doc = load("weekly-plan.synthetic.json")
            doc["source_items"][0]["human_approval"].update(patch)
            self.assertTrue(wp.validate_plan(doc, NOW), msg=str(patch))

    def test_day_outside_week_and_week_start_not_monday(self):
        with self.assertRaises(wp.PlanningError):
            wp.add_plan_item(self.doc, "plan-003", "event-001", "2026-12-14", "Attend", NOW)
        self.doc["week_start"] = "2026-12-08"
        self.assertTrue(wp.validate_plan(self.doc, NOW))

    def test_journal_needs_source_and_date(self):
        for patch in ({"source": None}, {"date": "2026-12-99"}, {"date": "2027-06-01"},
                      {"source": {"kind": "source_item", "ref": "event-pending"}},
                      {"source": {"kind": "plan_item", "ref": "plan-404"}},
                      {"source": {"kind": "source_item", "ref": "Event-001"}},
                      {"source": {"kind": "note", "ref": "x"}}):
            doc = load("weekly-plan.synthetic.json")
            entry = doc["journal"][0]
            for k, v in patch.items():
                if v is None:
                    entry.pop(k)
                else:
                    entry[k] = v
            self.assertTrue(wp.validate_plan(doc, NOW), msg=str(patch))
        doc = load("weekly-plan.synthetic.json")
        doc["journal"][0]["source"] = {"kind": "plan_item", "ref": "plan-001"}
        self.assertEqual(wp.validate_plan(doc, NOW), [])

    def test_unknown_and_state_keys(self):
        for mutate in (lambda d: d["plan_items"][0].update(status="scheduled"),
                       lambda d: d["plan_items"][0].update(extra={"state": "sent"}),
                       lambda d: d["journal"][0].update(mood="x"),
                       lambda d: d.update(registered=True),
                       lambda d: d["plan_items"][0].update(activity="x", day="2026-12-09T00:00:00")):
            doc = load("weekly-plan.synthetic.json")
            mutate(doc)
            self.assertTrue(wp.validate_plan(doc, NOW))

    def test_duplicate_plan_ids_and_lookalikes(self):
        doc = copy.deepcopy(self.doc)
        doc["plan_items"][1]["plan_item_id"] = "Plan-001"
        self.assertTrue(wp.validate_plan(doc, NOW))


class MetricsTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("visibility-metrics-records.synthetic.json")

    def metric(self, report, name):
        return next(m for m in report["metrics"] if m["name"] == name)

    def test_recomputed_values_and_explicit_denominators(self):
        report = vm.compute_metrics(self.doc, NOW)
        content = self.metric(report, "visibility.content_approval_rate")
        self.assertEqual((content["numerator"]["value"], content["denominator"]["value"], content["value"]), (1, 2, 0.5))
        self.assertIn("dropped", content["denominator"]["description"])
        self.assertEqual(self.metric(report, "participation.event_attendance_rate")["value"], round(2 / 3, 6))
        for m in report["metrics"]:
            self.assertEqual(m["timestamp"], NOW.isoformat())
            self.assertEqual(m["formula_version"], vm.FORMULA_VERSION)
            self.assertIn("scope", m)
        vm.verify_report(report, self.doc)
        self.assertEqual(report, vm.compute_metrics(copy.deepcopy(self.doc), NOW))

    def test_zero_denominator_is_not_applicable(self):
        self.doc["records"] = [r for r in self.doc["records"] if r["family"] != "career"]
        career = self.metric(vm.compute_metrics(self.doc, NOW), "career.draft_rate")
        self.assertIsNone(career["value"])
        self.assertEqual(career["status"], "not_applicable")
        self.assertEqual(career["denominator"]["value"], 0)
        only_dropped = [{"record_id": "rec-900", "family": "career", "date": "2026-12-01T00:00:00Z", "outcome": "dropped"}]
        self.doc["records"] += only_dropped
        self.assertEqual(self.metric(vm.compute_metrics(self.doc, NOW), "career.draft_rate")["status"], "not_applicable")
        empty = {**self.doc, "records": []}
        self.assertTrue(all(m["value"] is None for m in vm.compute_metrics(empty, NOW)["metrics"]))

    def test_forged_totals_are_refused(self):
        for forge in (lambda m: m["numerator"].update(value=2), lambda m: m["denominator"].update(value=1),
                      lambda m: m.update(value=1.0), lambda m: m.update(status="ok", value=0.0),
                      lambda m: m.update(timestamp="2026-12-06T12:00:01+00:00"),
                      lambda m: m.update(formula_version="v16-metrics-9.9.9"),
                      lambda m: m["scope"].update(families=["content"])):
            report = vm.compute_metrics(self.doc, NOW)
            forge(report["metrics"][0])
            with self.assertRaises(vm.MetricsError):
                vm.verify_report(report, self.doc)

    def test_report_envelope_forgery_refused(self):
        report = vm.compute_metrics(self.doc, NOW)
        report["metrics"].pop()
        with self.assertRaises(vm.MetricsError):
            vm.verify_report(report, self.doc)
        report = vm.compute_metrics(self.doc, NOW)
        report["bonus_total"] = 99
        with self.assertRaises(vm.MetricsError):
            vm.verify_report(report, self.doc)
        report = vm.compute_metrics(self.doc, NOW)
        report["metrics"][0]["extra"] = 1
        with self.assertRaises(vm.MetricsError):
            vm.verify_report(report, self.doc)

    def test_report_for_changed_records_is_refused(self):
        report = vm.compute_metrics(self.doc, NOW)
        self.doc["records"][1]["outcome"] = "achieved"
        with self.assertRaises(vm.MetricsError):
            vm.verify_report(report, self.doc)

    def test_scope_filter(self):
        scope = {"from": "2026-12-03T00:00:00Z", "to": "2026-12-04T23:59:59Z", "families": ["event", "content"]}
        report = vm.compute_metrics(self.doc, NOW, scope)
        self.assertEqual({m["name"] for m in report["metrics"]},
                         {"visibility.content_approval_rate", "participation.event_attendance_rate"})
        vm.verify_report(report, self.doc)
        full = vm.compute_metrics(self.doc, NOW)
        self.assertNotEqual(report["metrics"][0]["denominator"], full["metrics"][0]["denominator"])
        for bad in ({"from": "2026-12-05"}, {"from": "2026-12-05T00:00:00Z", "to": "2026-12-01T00:00:00Z"},
                    {"families": []}, {"families": ["nope"]}, {"project": "x"}):
            with self.assertRaises(vm.MetricsError):
                vm.compute_metrics(self.doc, NOW, bad)

    def test_bad_records_refused(self):
        for mutate in (lambda d: d["records"].append(dict(d["records"][0])),
                       lambda d: d["records"][0].update(record_id="REC-001"),
                       lambda d: d["records"][0].update(outcome="sent"),
                       lambda d: d["records"][0].update(outcome="published"),
                       lambda d: d["records"][0].update(family="followers"),
                       lambda d: d["records"][0].update(clicks=10),
                       lambda d: d["records"][0].update(date="2026-12-01"),
                       lambda d: d["records"][0].update(date="2027-01-01T00:00:00Z")):
            doc = load("visibility-metrics-records.synthetic.json")
            mutate(doc)
            with self.assertRaises(vm.MetricsError):
                vm.compute_metrics(doc, NOW)

    def test_naive_timestamp_refused(self):
        with self.assertRaises(vm.MetricsError):
            vm.compute_metrics(self.doc, datetime(2026, 12, 6))


class InboxTests(unittest.TestCase):
    def setUp(self):
        self.inbox = load("opportunity-inbox.synthetic.json")
        self.records = load("visibility-metrics-records.synthetic.json")

    def build(self):
        return inbox_mod.build_inbox(self.inbox, NOW)

    def test_normalised_dedup_keeps_all_provenance(self):
        built = self.build()
        event = next(i for i in built["items"] if i["item_id"] == "event-001")
        self.assertEqual(event["duplicate_count"], 2)
        self.assertEqual({p["source_id"] for p in event["provenance"]}, {"v14-discovery", "n3-job-board"})
        self.assertEqual(built["ambiguities"], [])
        self.assertTrue(all(i["provenance"] for i in built["items"]))
        self.assertEqual(built["excluded"][0]["normalised_id"], "job-old")

    def test_same_id_different_content_is_ambiguous_not_merged(self):
        self.inbox["sources"][2]["items"].append(
            {"item_id": "EVENT_001", "title": "A different meetup", "source_url": "https://example.invalid/e/other",
             "source_retrieved_at": "2026-12-03T09:00:00Z"})
        built = self.build()
        self.assertNotIn("event-001", [i["item_id"] for i in built["items"]])
        self.assertEqual(built["ambiguities"][0]["normalised_ids"], ["event-001"])
        self.assertTrue(built["ambiguities"][0]["needs_human_resolution"])
        self.assertEqual(len(built["ambiguities"][0]["provenance"]), 3)

    def test_same_url_different_ids_is_ambiguous(self):
        self.inbox["sources"][2]["items"].append(
            {"item_id": "idea-002", "title": "Other", "source_url": "https://EXAMPLE.invalid/j/1/",
             "source_retrieved_at": "2026-12-03T09:00:00Z"})
        built = self.build()
        ids = [a["normalised_ids"] for a in built["ambiguities"]]
        self.assertEqual(ids, [["idea-002", "job-001"]])
        self.assertNotIn("job-001", [i["item_id"] for i in built["items"]])

    def test_lookalike_and_malformed_ids_refused(self):
        for bad in ("event-001​", "еvent-001", "event－001xé", "", " ", "-", "a/b", "ev\nent", 5):
            doc = copy.deepcopy(self.inbox)
            doc["sources"][0]["items"][0]["item_id"] = bad
            self.assertTrue(inbox_mod.validate_inbox(doc), msg=repr(bad))
            with self.assertRaises(inbox_mod.InboxError):
                inbox_mod.build_inbox(doc, NOW)

    def test_fullwidth_ascii_folds_to_same_id(self):
        self.assertEqual(inbox_mod.normalise_id("Ｅvent-001"), "event-001")
        self.assertIsNone(inbox_mod.normalise_id("Еvent-001"))

    def test_duplicate_source_ids_unknown_keys_and_sent_states(self):
        for mutate in (lambda d: d["sources"][1].update(source_id="v14-discovery"),
                       lambda d: d["sources"][0].update(kind="v9"),
                       lambda d: d["sources"][0]["items"][0].update(status="published"),
                       lambda d: d["sources"][0]["items"][0].update(meta={"state": "sent"}),
                       lambda d: d["sources"][0]["items"][0].update(title="posted"),
                       lambda d: d.update(freshness_window_days=0),
                       lambda d: d["sources"][0]["items"][0].update(source_url="ftp://x")):
            doc = copy.deepcopy(self.inbox)
            mutate(doc)
            self.assertTrue(inbox_mod.validate_inbox(doc))

    def test_stale_and_future_items_excluded(self):
        self.inbox["sources"][0]["items"][1]["source_retrieved_at"] = "2026-12-10T09:00:00Z"
        built = self.build()
        reasons = {e["normalised_id"]: e["reason"] for e in built["excluded"]}
        self.assertIn("future", reasons["community-001"])
        self.assertIn("stale", reasons["job-old"])
        self.assertNotIn("community-001", [i["item_id"] for i in built["items"]])

    def test_weekly_report_uses_recomputed_metrics_and_lists_sources(self):
        report = inbox_mod.build_weekly_report(self.inbox, self.records, "2026-12-07", NOW)
        self.assertEqual([s["source_id"] for s in report["sources"]], ["v14-discovery", "n3-job-board", "v8-ideas"])
        self.assertEqual(report["metrics"], vm.compute_metrics(self.records, NOW))
        self.assertTrue(all(i["provenance"] for i in report["items"]))
        self.assertFalse(report["safety"]["published"])
        inbox_mod.verify_weekly_report(report, self.inbox, self.records)

    def test_forged_weekly_report_refused(self):
        for forge in (lambda r: r["metrics"]["metrics"][0].update(value=1.0),
                      lambda r: r["items"].append({"item_id": "forged-001"}),
                      lambda r: r["items"][0].update(provenance=[]),
                      lambda r: r["sources"].pop(),
                      lambda r: r.update(note="all good"),
                      lambda r: r["metrics"]["metrics"][1]["denominator"].update(value=99)):
            report = inbox_mod.build_weekly_report(self.inbox, self.records, "2026-12-07", NOW)
            forge(report)
            with self.assertRaises(inbox_mod.InboxError):
                inbox_mod.verify_weekly_report(report, self.inbox, self.records)

    def test_report_with_ambiguity_still_lists_it(self):
        self.inbox["sources"][2]["items"].append(
            {"item_id": "event-001", "title": "Other", "source_url": "https://example.invalid/x",
             "source_retrieved_at": "2026-12-03T09:00:00Z"})
        report = inbox_mod.build_weekly_report(self.inbox, self.records, "2026-12-07", NOW)
        self.assertEqual(len(report["ambiguities"]), 1)
        inbox_mod.verify_weekly_report(report, self.inbox, self.records)

    def test_bad_week_start_and_bad_records_refused(self):
        for week in ("2026-12-08", "2026-12-07T00:00:00Z", "nope", None):
            with self.assertRaises(inbox_mod.InboxError):
                inbox_mod.build_weekly_report(self.inbox, self.records, week, NOW)
        self.records["records"][0]["outcome"] = "sent"
        with self.assertRaises(inbox_mod.InboxError):
            inbox_mod.build_weekly_report(self.inbox, self.records, "2026-12-07", NOW)


class CliAndSafetyTests(unittest.TestCase):
    def test_no_network_or_messaging_imports(self):
        for name in ("relationship_followup", "weekly_planning", "visibility_metrics", "opportunity_inbox"):
            text = (ROOT / "tools" / f"{name}.py").read_text(encoding="utf-8")
            for banned in ("import socket", "import requests", "urllib.request", "smtplib", "subprocess", "http.client"):
                self.assertNotIn(banned, text, msg=f"{name} uses {banned}")

    def test_clis(self):
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(rf.main([str(FIX / "relationship-followup.synthetic.json"), "--now", "2026-12-06T12:00:00Z"]), 0)
            self.assertEqual(wp.main([str(FIX / "weekly-plan.synthetic.json"), "--now", "2026-12-06T12:00:00Z"]), 0)
            self.assertEqual(vm.main([str(FIX / "visibility-metrics-records.synthetic.json"), "--generated-at", "2026-12-06T12:00:00Z"]), 0)
            self.assertEqual(inbox_mod.main([str(FIX / "opportunity-inbox.synthetic.json"),
                                             str(FIX / "visibility-metrics-records.synthetic.json"),
                                             "--week-start", "2026-12-07", "--now", "2026-12-06T12:00:00Z"]), 0)


class ReviewFixTests(unittest.TestCase):
    def test_v12_rejection_is_sticky_after_expiry_and_sibling_approval(self):
        doc = load("relationship-followup.synthetic.json")
        approved = rf.approve_followup(doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW)
        fu = approved["relationships"][0]["followups"][0]
        digest = rf.followup_hash("synthetic-contact-001", fu)
        fu["approvals"].insert(0, {"reviewer": "other-reviewer", "decision": "rejected",
                                   "approved_at": "2026-12-03T12:00:00+00:00", "expires_at": "2026-12-04T12:00:00+00:00",
                                   "content_hash": digest})
        out = {f["followup_id"]: f for f in rf.evaluate_followups(approved, NOW)["followups"]}
        self.assertNotEqual(out["followup-001"]["effective_state"], "ready_for_human_send")
        with self.assertRaises(rf.FollowupError):
            rf.mark_ready(approved, "synthetic-contact-001", "followup-001", NOW)

    def test_v12_approval_before_consent_and_future_consent(self):
        doc = load("relationship-followup.synthetic.json")
        fu = doc["relationships"][0]["followups"][0]
        fu["approvals"] = [{"reviewer": "synthetic-reviewer", "decision": "approved", "approved_at": "2026-11-19T10:00:00+00:00",
                            "expires_at": "2026-12-30T10:00:00+00:00",
                            "content_hash": rf.followup_hash("synthetic-contact-001", fu)}]
        out = {f["followup_id"]: f for f in rf.evaluate_followups(doc, NOW)["followups"]}
        self.assertEqual(out["followup-001"]["effective_state"], "draft_awaiting_approval")
        doc = load("relationship-followup.synthetic.json")
        doc["relationships"][0]["consent"]["recorded_at"] = "2026-12-06T12:00:30Z"
        out = {f["followup_id"]: f for f in rf.evaluate_followups(doc, NOW)["followups"]}
        self.assertEqual(out["followup-001"]["effective_state"], "blocked")

    def test_v12_non_timedelta_ttl(self):
        doc = load("relationship-followup.synthetic.json")
        for ttl in (5, "7", None, 1.5):
            with self.assertRaises(rf.FollowupError):
                rf.approve_followup(doc, "synthetic-contact-001", "followup-001", "synthetic-reviewer", NOW, ttl)

    def test_v15_journal_not_before_source_dates(self):
        for src in ({"kind": "source_item", "ref": "event-001"}, {"kind": "plan_item", "ref": "plan-001"}):
            doc = load("weekly-plan.synthetic.json")
            doc["journal"][0]["source"] = src
            doc["journal"][0]["date"] = "2026-12-01"
            self.assertTrue(wp.validate_plan(doc, NOW), msg=str(src))
            doc["journal"][0]["date"] = "2026-12-02"
            self.assertEqual(wp.validate_plan(doc, NOW), [])

    def test_v15_requires_now_and_compares_utc_dates(self):
        doc = load("weekly-plan.synthetic.json")
        self.assertTrue(wp.validate_plan(doc))
        self.assertTrue(wp.validate_plan(doc, datetime(2026, 12, 6)))
        doc["journal"][0]["date"] = "2026-12-07"
        self.assertTrue(wp.validate_plan(doc, datetime(2026, 12, 6, 23, 30, tzinfo=timezone.utc)))
        east = datetime(2026, 12, 7, 8, 0, tzinfo=timezone(timedelta(hours=10)))
        self.assertTrue(wp.validate_plan(doc, east))
        doc["journal"][0]["date"] = "2026-12-06"
        self.assertEqual(wp.validate_plan(doc, east), [])

    def test_v15_week_start_must_be_plain_iso_date(self):
        doc = load("weekly-plan.synthetic.json")
        doc["week_start"] = "2026-W50-1"
        self.assertTrue(wp.validate_plan(doc, NOW))

    def test_v15_unhashable_refs_give_errors_not_exceptions(self):
        for kind in ("source_item", "plan_item"):
            doc = load("weekly-plan.synthetic.json")
            doc["journal"][0]["source"] = {"kind": kind, "ref": []}
            self.assertTrue(wp.validate_plan(doc, NOW))
        doc = load("weekly-plan.synthetic.json")
        doc["plan_items"][0]["source_item_id"] = []
        self.assertTrue(wp.validate_plan(doc, NOW))
        doc = load("weekly-plan.synthetic.json")
        doc["plan_items"][0]["plan_item_id"] = []
        self.assertTrue(wp.validate_plan(doc, NOW))
        for bad in (None, [], "x"):
            with self.assertRaises(wp.PlanningError):
                wp.add_plan_item(bad, "plan-009", "event-001", "2026-12-09", "x", NOW)

    def test_v16_scope_family_types_and_strict_value_types(self):
        doc = load("visibility-metrics-records.synthetic.json")
        for fams in ([[1]], [1], [{}], "content"):
            with self.assertRaises(vm.MetricsError):
                vm.compute_metrics(doc, NOW, {"families": fams})
        doc["records"] = [r for r in doc["records"] if r["family"] != "event"]
        doc["records"].append({"record_id": "rec-800", "family": "event", "date": "2026-12-01T00:00:00Z", "outcome": "achieved"})
        for forge in (lambda m: m["numerator"].update(value=True), lambda m: m["denominator"].update(value=1.0),
                      lambda m: m["numerator"].update(value=1.0)):
            report = vm.compute_metrics(doc, NOW)
            forge(next(m for m in report["metrics"] if m["name"].startswith("participation")))
            with self.assertRaises(vm.MetricsError):
                vm.verify_report(report, doc)

    def test_v17_bad_urls_and_window_overflow(self):
        inbox = load("opportunity-inbox.synthetic.json")
        inbox["sources"][0]["items"][0]["source_url"] = "http://[::1"
        self.assertTrue(inbox_mod.validate_inbox(inbox))
        with self.assertRaises(inbox_mod.InboxError):
            inbox_mod.build_inbox(inbox, NOW)
        inbox = load("opportunity-inbox.synthetic.json")
        for days in (10 ** 12, 10 ** 400):
            inbox["freshness_window_days"] = days
            self.assertTrue(inbox_mod.validate_inbox(inbox))
            with self.assertRaises(inbox_mod.InboxError):
                inbox_mod.build_inbox(inbox, NOW)

    def _same_id(self, url_b, title_b="Synthetic Meetup"):
        inbox = load("opportunity-inbox.synthetic.json")
        inbox["sources"][1]["items"][0] = {"item_id": "event-001", "title": title_b, "source_url": url_b,
                                           "source_retrieved_at": "2026-12-03T09:00:00Z"}
        return inbox_mod.build_inbox(inbox, NOW)

    def test_v17_url_normalisation(self):
        built = self._same_id("https://example.invalid/e/1#other")
        self.assertEqual(len(built["ambiguities"]), 1)
        for same in ("https://example.invalid:443/e/1", "https://example.invalid//e//1", "HTTPS://Example.Invalid/e/1/"):
            built = self._same_id(same)
            self.assertEqual(built["ambiguities"], [], msg=same)
        built = self._same_id("http://example.invalid/e/1")
        self.assertEqual(len(built["ambiguities"]), 1)

    def test_v17_fragment_only_difference_between_different_ids_is_not_ambiguous(self):
        inbox = load("opportunity-inbox.synthetic.json")
        inbox["sources"][2]["items"] = [
            {"item_id": "frag-a", "title": "A", "source_url": "https://example.invalid/p#a", "source_retrieved_at": "2026-12-03T09:00:00Z"},
            {"item_id": "frag-b", "title": "B", "source_url": "https://example.invalid/p#b", "source_retrieved_at": "2026-12-03T09:00:00Z"}]
        built = inbox_mod.build_inbox(inbox, NOW)
        self.assertEqual(built["ambiguities"], [])

    def test_v17_output_independent_of_source_order(self):
        inbox = load("opportunity-inbox.synthetic.json")
        flipped = copy.deepcopy(inbox)
        flipped["sources"].reverse()
        for s in flipped["sources"]:
            s["items"].reverse()
        self.assertEqual(inbox_mod.build_inbox(inbox, NOW)["items"], inbox_mod.build_inbox(flipped, NOW)["items"])

    def test_v17_stale_same_id_different_content_is_ambiguous(self):
        inbox = load("opportunity-inbox.synthetic.json")
        inbox["sources"][2]["items"].append({"item_id": "event-001", "title": "Old different", "source_url": "https://example.invalid/old",
                                             "source_retrieved_at": "2026-10-01T09:00:00Z"})
        built = inbox_mod.build_inbox(inbox, NOW)
        self.assertNotIn("event-001", [i["item_id"] for i in built["items"]])
        self.assertEqual([a["normalised_ids"] for a in built["ambiguities"]], [["event-001"]])

    def test_v17_week_start_plain_iso_monday(self):
        for week in ("2026-W50-1", "20261207", "2026-12-07 "):
            with self.assertRaises(inbox_mod.InboxError):
                inbox_mod.build_weekly_report(load("opportunity-inbox.synthetic.json"),
                                              load("visibility-metrics-records.synthetic.json"), week, NOW)


    def test_v12_earliest_approval_chosen_by_parsed_time(self):
        doc = load("relationship-followup.synthetic.json")
        fu = doc["relationships"][0]["followups"][0]
        digest = rf.followup_hash("synthetic-contact-001", fu)
        mk = lambda who, at: {"reviewer": who, "decision": "approved", "approved_at": at,
                              "expires_at": "2026-12-20T00:00:00+00:00", "content_hash": digest}
        fu["approvals"] = [mk("reviewer-late", "2026-12-05T06:00:00Z"), mk("reviewer-early", "2026-12-05T10:00:00+05:00")]
        out = {f["followup_id"]: f for f in rf.evaluate_followups(doc, NOW)["followups"]}
        self.assertEqual(out["followup-001"]["approved_by"], "reviewer-early")

    def test_v17_weekly_report_names_type_only_differences(self):
        inbox = load("opportunity-inbox.synthetic.json")
        records = load("visibility-metrics-records.synthetic.json")
        report = inbox_mod.build_weekly_report(inbox, records, "2026-12-07", NOW)
        report["metrics"]["metrics"][0]["denominator"]["value"] = float(report["metrics"]["metrics"][0]["denominator"]["value"])
        with self.assertRaises(inbox_mod.InboxError) as ctx:
            inbox_mod.verify_weekly_report(report, inbox, records)
        self.assertIn("metrics", str(ctx.exception))
        self.assertNotIn("[]", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
