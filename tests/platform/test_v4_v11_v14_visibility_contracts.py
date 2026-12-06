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


if __name__ == "__main__":
    unittest.main()
