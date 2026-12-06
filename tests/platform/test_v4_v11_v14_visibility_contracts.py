from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.personal_visibility_v4_v11_v14 import (  # noqa: E402
    VisibilityError, evaluate_discovery, mark_outreach_ready, validate_brand_model,
    validate_discovery, validate_relationships,
)

try:
    import jsonschema
except ImportError:  # optional, as in other visibility tests
    jsonschema = None

FIX = ROOT / "tests/platform/fixtures"
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


class SchemaTests(unittest.TestCase):
    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_fixtures_match_schemas(self):
        pairs = [
            ("personal-visibility-brand-model.schema.json", "personal-visibility-brand-model.synthetic.json"),
            ("personal-visibility-relationship-context.schema.json", "personal-visibility-relationships.synthetic.json"),
            ("personal-visibility-community-discovery.schema.json", "personal-visibility-discovery.synthetic.json"),
        ]
        for schema, fixture in pairs:
            jsonschema.Draft202012Validator(load_schema(schema)).validate(load(fixture))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schema_rejects_published_state_and_missing_approval(self):
        rel = load("personal-visibility-relationships.synthetic.json")
        rel["relationships"][0]["outreach_drafts"][0]["state"] = "sent"
        validator = jsonschema.Draft202012Validator(load_schema("personal-visibility-relationship-context.schema.json"))
        self.assertFalse(validator.is_valid(rel))
        disc = load("personal-visibility-discovery.synthetic.json")
        del disc["items"][0]["human_approval"]
        validator = jsonschema.Draft202012Validator(load_schema("personal-visibility-community-discovery.schema.json"))
        self.assertFalse(validator.is_valid(disc))


class BrandModelTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("personal-visibility-brand-model.synthetic.json")

    def test_fixture_valid(self):
        self.assertEqual(validate_brand_model(self.doc), [])

    def test_four_workflows_required(self):
        del self.doc["workflows"]["weekly"]
        self.assertTrue(any("workflows.weekly" in e for e in validate_brand_model(self.doc)))

    def test_pillar_needs_audience_evidence_and_claim_limit(self):
        for field in ("audience", "evidence_requirement", "claim_limit"):
            doc = copy.deepcopy(self.doc)
            del doc["pillars"][0][field]
            self.assertTrue(any(field in e for e in validate_brand_model(doc)), field)

    def test_blank_claim_limit_rejected(self):
        self.doc["pillars"][0]["claim_limit"] = "  "
        self.assertTrue(validate_brand_model(self.doc))

    def test_confirmed_pillar_needs_confirmation_ref(self):
        self.doc["pillars"][0]["hypothesis_status"] = "confirmed"
        self.assertTrue(any("confirmation_ref" in e for e in validate_brand_model(self.doc)))

    def test_external_step_requires_human_approval(self):
        del self.doc["workflows"]["content"]["steps"][1]["human_approval"]
        self.assertTrue(any("human_approval" in e for e in validate_brand_model(self.doc)))

    def test_unknown_pillar_ref_rejected(self):
        self.doc["workflows"]["content"]["steps"][0]["pillar_refs"] = ["nope"]
        self.assertTrue(any("unknown pillar" in e for e in validate_brand_model(self.doc)))

    def test_non_synthetic_or_live_rejected(self):
        self.doc["synthetic"] = False
        self.doc["live_evidence"] = True
        self.assertEqual(len(validate_brand_model(self.doc)), 2)

    def test_published_state_forbidden(self):
        self.doc["workflows"]["content"]["steps"][1]["human_approval"]["state"] = "published"
        self.assertTrue(validate_brand_model(self.doc))


class RelationshipTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("personal-visibility-relationships.synthetic.json")

    def test_fixture_valid(self):
        self.assertEqual(validate_relationships(self.doc), [])

    def test_mark_ready_with_consent_stays_draft_first(self):
        result = mark_outreach_ready(self.doc["relationships"][0], "draft-001")
        self.assertEqual(result["outreach_drafts"][0]["state"], "ready_for_human_send")
        self.assertEqual(result["outreach_drafts"][0]["human_approval"]["state"], "pending")
        self.assertEqual(self.doc["relationships"][0]["outreach_drafts"][0]["state"], "draft")

    def test_mark_ready_without_consent_refused(self):
        with self.assertRaises(VisibilityError):
            mark_outreach_ready(self.doc["relationships"][1], "draft-002")

    def test_withdrawn_or_declined_consent_refused(self):
        for state in ("withdrawn", "declined", "requested"):
            rec = copy.deepcopy(self.doc["relationships"][0])
            rec["consent"] = {"state": state}
            with self.assertRaises(VisibilityError):
                mark_outreach_ready(rec, "draft-001")

    def test_ready_state_in_data_without_consent_invalid(self):
        self.doc["relationships"][1]["outreach_drafts"][0]["state"] = "ready_for_human_send"
        self.assertTrue(any("without recorded consent" in e for e in validate_relationships(self.doc)))

    def test_granted_consent_needs_evidence(self):
        del self.doc["relationships"][0]["consent"]["evidence_ref"]
        self.assertTrue(validate_relationships(self.doc))

    def test_source_required(self):
        del self.doc["relationships"][0]["source"]
        self.assertTrue(any(".source" in e for e in validate_relationships(self.doc)))

    def test_sent_state_forbidden(self):
        self.doc["relationships"][0]["outreach_drafts"][0]["state"] = "sent"
        self.assertTrue(validate_relationships(self.doc))

    def test_draft_needs_human_approval(self):
        del self.doc["relationships"][0]["outreach_drafts"][0]["human_approval"]
        self.assertTrue(validate_relationships(self.doc))

    def test_real_person_flag_rejected(self):
        self.doc["relationships"][0]["synthetic_person"] = False
        self.assertTrue(validate_relationships(self.doc))


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("personal-visibility-discovery.synthetic.json")

    def test_fixture_valid(self):
        self.assertEqual(validate_discovery(self.doc), [])

    def test_stale_flagged_and_excluded(self):
        result = evaluate_discovery(self.doc, NOW)
        self.assertEqual([i["item_id"] for i in result["recommended"]], ["evt-fresh", "com-fresh"])
        self.assertEqual([i["item_id"] for i in result["flagged_stale"]], ["evt-stale"])
        self.assertIn("evt-stale", [i["item_id"] for i in result["excluded"]])
        self.assertEqual(result["safety"], {"published": False, "sent": False, "external_writes": False, "network": False})

    def test_window_boundary_and_narrowing(self):
        self.doc["freshness_window_days"] = 4
        result = evaluate_discovery(self.doc, NOW)
        self.assertEqual([i["item_id"] for i in result["recommended"]], ["com-fresh"])

    def test_missing_source_url_or_timestamp_invalid(self):
        for field in ("source_url", "source_retrieved_at"):
            doc = copy.deepcopy(self.doc)
            del doc["items"][0][field]
            self.assertTrue(validate_discovery(doc), field)
            with self.assertRaises(VisibilityError):
                evaluate_discovery(doc, NOW)

    def test_non_http_url_and_naive_timestamp_invalid(self):
        self.doc["items"][0]["source_url"] = "file:///etc/passwd"
        self.doc["items"][1]["source_retrieved_at"] = "2026-12-01T08:00:00"
        self.assertEqual(len(validate_discovery(self.doc)), 2)

    def test_started_event_and_rejected_item_excluded(self):
        self.doc["items"][0]["event_start"] = "2026-12-05T18:00:00Z"
        self.doc["items"][2]["human_approval"]["state"] = "rejected"
        result = evaluate_discovery(self.doc, NOW)
        self.assertEqual(result["recommended"], [])

    def test_future_retrieval_excluded(self):
        self.doc["items"][2]["source_retrieved_at"] = "2027-01-01T00:00:00Z"
        result = evaluate_discovery(self.doc, NOW)
        self.assertNotIn("com-fresh", [i["item_id"] for i in result["recommended"]])

    def test_approval_required_on_every_item(self):
        del self.doc["items"][2]["human_approval"]
        self.assertTrue(validate_discovery(self.doc))

    def test_published_state_forbidden(self):
        self.doc["items"][0]["human_approval"]["state"] = "published"
        self.assertTrue(validate_discovery(self.doc))


class ReviewFixTests(unittest.TestCase):
    def brand(self):
        return load("personal-visibility-brand-model.synthetic.json")

    def rel(self):
        return load("personal-visibility-relationships.synthetic.json")

    def disc(self):
        return load("personal-visibility-discovery.synthetic.json")

    def test_publication_state_bypasses_rejected(self):
        cases = [
            ("publication_state", "published"), ("Status", "Sent"), ("state", " sent"),
            ("published", True), ("scheduled_at", "2026-12-10T10:00:00Z"), ("sent_at", "2026-12-10T10:00:00Z"),
            ("delivery_status", "delivered"), ("note_state", "SCHEDULED"),
        ]
        for key, value in cases:
            for build, check in ((self.rel, validate_relationships), (self.disc, validate_discovery)):
                doc = build()
                target = doc["relationships"][0]["outreach_drafts"][0] if build == self.rel else doc["items"][0]
                target[key] = value
                self.assertTrue(check(doc), (key, value))
        doc = self.rel()
        doc["relationships"][0]["outreach_drafts"][0]["body"] = " Sent "
        self.assertTrue(validate_relationships(doc))

    def test_mark_ready_refuses_rejected_or_unapproved_draft(self):
        rec = self.rel()["relationships"][0]
        rec["outreach_drafts"][0]["state"] = "rejected"
        with self.assertRaises(VisibilityError):
            mark_outreach_ready(rec, "draft-001")
        rec = self.rel()["relationships"][0]
        rec["outreach_drafts"][0]["human_approval"]["state"] = "rejected"
        with self.assertRaises(VisibilityError):
            mark_outreach_ready(rec, "draft-001")
        del rec["outreach_drafts"][0]["human_approval"]
        with self.assertRaises(VisibilityError):
            mark_outreach_ready(rec, "draft-001")

    def test_ready_draft_with_rejected_approval_invalid(self):
        doc = self.rel()
        draft = doc["relationships"][0]["outreach_drafts"][0]
        draft["state"] = "ready_for_human_send"
        draft["human_approval"]["state"] = "rejected"
        self.assertTrue(any("rejected human_approval" in e for e in validate_relationships(doc)))

    def test_action_text_overrides_external_facing_false(self):
        doc = self.brand()
        step = doc["workflows"]["weekly"]["steps"][0]
        step["action"] = "Email the summary to followers"
        self.assertTrue(any("implies an external action" in e for e in validate_brand_model(doc)))

    def test_extra_workflows_and_malformed_steps_validated(self):
        doc = self.brand()
        doc["workflows"]["extra"] = {"cadence": "daily", "steps": [{"step_id": "x", "role": "r", "action": "Post a comment", "output": "o", "external_facing": True}]}
        self.assertTrue(any("workflows.extra" in e for e in validate_brand_model(doc)))
        doc = self.brand()
        doc["workflows"]["extra"] = {"cadence": "daily", "steps": ["oops", 5]}
        self.assertTrue(validate_brand_model(doc))

    def test_unknown_keys_rejected_everywhere(self):
        doc = self.brand()
        doc["pillars"][0]["extra"] = 1
        self.assertTrue(any("unknown key" in e for e in validate_brand_model(doc)))
        doc = self.brand()
        doc["workflows"]["content"]["steps"][1]["human_approval"]["extra"] = 1
        self.assertTrue(any("unknown key" in e for e in validate_brand_model(doc)))
        doc = self.rel()
        doc["relationships"][0]["source"]["extra"] = 1
        self.assertTrue(any("unknown key" in e for e in validate_relationships(doc)))
        doc = self.disc()
        doc["items"][0]["extra"] = 1
        self.assertTrue(any("unknown key" in e for e in validate_discovery(doc)))
        doc = self.disc()
        doc["extra"] = 1
        self.assertTrue(any("unknown key" in e for e in validate_discovery(doc)))

    def test_malformed_input_returns_errors_not_exceptions(self):
        for fn in (validate_brand_model, validate_relationships, validate_discovery):
            self.assertTrue(fn([]))
            self.assertTrue(fn(None))
        doc = self.brand()
        doc["pillars"] = ["x", 3]
        doc["workflows"]["content"]["steps"][0]["pillar_refs"] = "applied-engineering-notes"
        self.assertTrue(validate_brand_model(doc))
        doc = self.rel()
        doc["relationships"] = [5, {"contact_ref": "a", "outreach_drafts": [7], "consent": [], "source": 3}]
        self.assertTrue(validate_relationships(doc))
        doc = self.disc()
        doc["items"] = [None, {"item_id": ["a"], "kind": "community"}, {"item_id": {"a": 1}}]
        self.assertTrue(validate_discovery(doc))
        with self.assertRaises(VisibilityError):
            evaluate_discovery(doc, NOW)

    def test_future_retrieval_beyond_one_minute_excluded(self):
        doc = self.disc()
        doc["items"][2]["source_retrieved_at"] = "2026-12-06T12:02:00Z"
        result = evaluate_discovery(doc, NOW)
        self.assertNotIn("com-fresh", [i["item_id"] for i in result["recommended"]])
        doc["items"][2]["source_retrieved_at"] = "2026-12-06T12:00:30Z"
        self.assertIn("com-fresh", [i["item_id"] for i in evaluate_discovery(doc, NOW)["recommended"]])

    def test_fixtures_pass_without_jsonschema(self):
        self.assertEqual(validate_brand_model(self.brand()), [])
        self.assertEqual(validate_relationships(self.rel()), [])
        self.assertEqual(validate_discovery(self.disc()), [])


if __name__ == "__main__":
    unittest.main()
