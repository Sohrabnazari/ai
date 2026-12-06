from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.content_lifecycle import (  # noqa: E402
    CHANNEL_RULES, STATES, LifecycleError, channel_problems, edit_proposal, transition, validate_lifecycle,
)
from tools.content_proposal import (  # noqa: E402
    ProposalError, approve, check_approval, content_hash, validate_proposal,
)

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


def fresh_record(proposal=None):
    proposal = copy.deepcopy(proposal or load("content-proposal.synthetic.json"))
    return {"schema_version": "1.0", "synthetic": True, "live_evidence": False, "record_id": "rec-test-001",
            "state": "draft", "proposal": proposal, "history": []}


def to_approved():
    rec = fresh_record()
    rec = transition(rec, "in_review", "synthetic-author", NOW)
    rec["proposal"] = approve(rec["proposal"], "synthetic-reviewer", NOW)
    return transition(rec, "approved", "synthetic-reviewer", NOW)


class SchemaTests(unittest.TestCase):
    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_fixtures_match_schemas(self):
        jsonschema.Draft202012Validator(schema("content-proposal.schema.json")).validate(load("content-proposal.synthetic.json"))
        jsonschema.Draft202012Validator(schema("content-lifecycle.schema.json")).validate(load("content-lifecycle.synthetic.json"))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schemas_reject_published_state_extra_field_and_bad_id(self):
        lifecycle = jsonschema.Draft202012Validator(schema("content-lifecycle.schema.json"))
        rec = load("content-lifecycle.synthetic.json")
        rec["state"] = "published"
        self.assertFalse(lifecycle.is_valid(rec))
        proposal = jsonschema.Draft202012Validator(schema("content-proposal.schema.json"))
        doc = load("content-proposal.synthetic.json")
        doc["extra"] = 1
        self.assertFalse(proposal.is_valid(doc))
        doc = load("content-proposal.synthetic.json")
        doc["author"] = "Synthetic-Author"
        self.assertFalse(proposal.is_valid(doc))


class ProposalTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("content-proposal.synthetic.json")

    def test_fixture_valid(self):
        self.assertEqual(validate_proposal(self.doc), [])

    def test_claim_without_evidence_rejected(self):
        self.doc["claims"][0]["evidence_refs"] = []
        self.assertTrue(any("unsupported claim" in e for e in validate_proposal(self.doc)))
        del self.doc["claims"][0]["evidence_refs"]
        self.assertTrue(any("unsupported claim" in e for e in validate_proposal(self.doc)))

    def test_claim_citing_nonexistent_evidence_rejected(self):
        self.doc["claims"][0]["evidence_refs"] = ["ev-missing"]
        self.assertTrue(any("nonexistent evidence" in e for e in validate_proposal(self.doc)))

    def test_claim_citing_case_variant_of_evidence_rejected(self):
        self.doc["claims"][0]["evidence_refs"] = ["EV-ONE"]
        self.assertTrue(any("nonexistent evidence" in e for e in validate_proposal(self.doc)))
        self.doc["claims"][0]["evidence_refs"] = ["ev-one "]
        self.assertTrue(validate_proposal(self.doc))

    def test_claim_text_must_be_in_body(self):
        self.doc["claims"][0]["text"] = "increased revenue tenfold"
        self.assertTrue(any("verbatim" in e for e in validate_proposal(self.doc)))

    def test_no_claims_or_no_evidence_rejected(self):
        self.doc["claims"] = []
        self.assertTrue(validate_proposal(self.doc))
        doc = load("content-proposal.synthetic.json")
        doc["evidence"] = []
        self.assertTrue(validate_proposal(doc))

    def test_evidence_fields_required(self):
        for field in ("source", "retrieved_at", "sha256"):
            doc = load("content-proposal.synthetic.json")
            del doc["evidence"][0][field]
            self.assertTrue(any(field in e for e in validate_proposal(doc)), field)

    def test_bad_evidence_hash_and_date(self):
        self.doc["evidence"][0]["sha256"] = "A" * 64
        self.assertTrue(validate_proposal(self.doc))
        doc = load("content-proposal.synthetic.json")
        doc["evidence"][0]["retrieved_at"] = "2026-11-20T09:00:00"
        self.assertTrue(validate_proposal(doc))

    def test_evidence_url_scheme(self):
        self.doc["evidence"][0]["source"]["url"] = "file:///etc/passwd"
        self.assertTrue(validate_proposal(self.doc))

    def test_extra_fields_rejected_at_every_level(self):
        for path in (None, "claims", "evidence", "disclosures", "source"):
            doc = load("content-proposal.synthetic.json")
            target = doc
            if path == "claims":
                target = doc["claims"][0]
            elif path == "evidence":
                target = doc["evidence"][0]
            elif path == "source":
                target = doc["evidence"][0]["source"]
            elif path == "disclosures":
                target = doc["disclosures"]
            target["surprise"] = "x"
            self.assertTrue(any("surprise" in e for e in validate_proposal(doc)), path)

    def test_synthetic_flags_required(self):
        self.doc["synthetic"] = False
        self.assertTrue(validate_proposal(self.doc))
        doc = load("content-proposal.synthetic.json")
        doc["live_evidence"] = True
        self.assertTrue(validate_proposal(doc))

    def test_nested_published_states_rejected(self):
        for variant in ("published", "Published", "  PUBLISHED  ", "sent", "Scheduled", "SENT\t"):
            doc = load("content-proposal.synthetic.json")
            doc["claims"][0]["status"] = variant
            self.assertTrue(validate_proposal(doc), variant)
            doc = load("content-proposal.synthetic.json")
            doc["evidence"][0]["source"]["description"] = variant
            self.assertTrue(any("draft-first" in e for e in validate_proposal(doc)), variant)

    def test_published_key_anywhere_rejected(self):
        doc = load("content-proposal.synthetic.json")
        doc["disclosures"]["Published_At"] = "2026-12-06"
        self.assertTrue(any("draft-first" in e for e in validate_proposal(doc)))

    def test_non_object_inputs_do_not_raise(self):
        for bad in (None, [], "x", 3, {"schema_version": "1.0"}):
            self.assertTrue(validate_proposal(bad))
        self.doc["claims"] = ["nope"]
        self.assertTrue(validate_proposal(self.doc))


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("content-proposal.synthetic.json")

    def test_approval_valid_for_current_hash(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        approval, reasons = check_approval(approved, NOW + timedelta(days=1))
        self.assertEqual(reasons, [])
        self.assertEqual(approval["content_hash"], content_hash(approved))

    def test_no_approval_means_not_approved(self):
        approval, reasons = check_approval(self.doc, NOW)
        self.assertIsNone(approval)
        self.assertTrue(reasons)

    def test_self_approval_refused(self):
        with self.assertRaises(ProposalError):
            approve(self.doc, "synthetic-author", NOW)

    def test_reviewer_id_variants_refused(self):
        for reviewer in ("Synthetic-Author", "synthetic-author ", " synthetic-author", "SYNTHETIC-AUTHOR",
                         "synthetic-author\n", "synthetic‑author", "sуnthetic-author",
                         "synthetic-authоr", "synthetіc-reviewer", "ｓynthetic-reviewer", ""):
            with self.assertRaises(ProposalError, msg=repr(reviewer)):
                approve(self.doc, reviewer, NOW)

    def test_unicode_lookalike_author_or_ids_invalid(self):
        for field, value in (("author", "synthetіc-author"), ("proposal_id", "prop-linkedіn-001")):
            doc = load("content-proposal.synthetic.json")
            doc[field] = value
            self.assertTrue(any(field in e for e in validate_proposal(doc)), field)

    def test_recorded_self_approval_rejected_by_validator(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        approved["approvals"][0]["reviewer"] = "synthetic-author"
        self.assertTrue(any("self-approval" in e for e in validate_proposal(approved)))
        self.assertIsNone(check_approval(approved, NOW)[0])

    def test_recorded_reviewer_case_variant_of_author_rejected(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        approved["approvals"][0]["reviewer"] = "Synthetic-Author"
        self.assertIsNone(check_approval(approved, NOW)[0])

    def test_any_edit_invalidates_approval(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        edits = [("body", approved["body"] + " "), ("title", "new title"), ("channel", "blog")]
        for field, value in edits:
            doc = copy.deepcopy(approved)
            doc[field] = value
            approval, reasons = check_approval(doc, NOW)
            self.assertIsNone(approval, field)
        doc = copy.deepcopy(approved)
        doc["evidence"][0]["sha256"] = "c" * 64
        self.assertIsNone(check_approval(doc, NOW)[0])
        doc = copy.deepcopy(approved)
        doc["disclosures"]["ai_assistance"] = "None."
        self.assertIsNone(check_approval(doc, NOW)[0])
        doc = copy.deepcopy(approved)
        doc["claims"][0]["evidence_refs"] = ["ev-two"]
        self.assertIsNone(check_approval(doc, NOW)[0])

    def test_approval_for_older_hash_rejected(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        edited = copy.deepcopy(approved)
        edited["body"] = edited["body"] + " Extra sentence."
        reasons = check_approval(edited, NOW)[1]
        self.assertTrue(any("different content hash" in r for r in reasons))

    def test_old_hash_approval_cannot_be_laundered_by_new_valid_hash_entry_of_other_proposal(self):
        a = approve(self.doc, "synthetic-reviewer", NOW)
        other = copy.deepcopy(self.doc)
        other["body"] += " More."
        other["approvals"] = a["approvals"]
        self.assertIsNone(check_approval(other, NOW)[0])

    def test_expired_approval_rejected(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW, ttl=timedelta(days=1))
        self.assertIsNotNone(check_approval(approved, NOW + timedelta(hours=23))[0])
        for later in (timedelta(days=1), timedelta(days=2)):
            approval, reasons = check_approval(approved, NOW + later)
            self.assertIsNone(approval)
            self.assertIn("approval expired", reasons)

    def test_future_dated_approval_rejected(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW + timedelta(days=2))
        self.assertIsNone(check_approval(approved, NOW)[0])

    def test_ttl_bounds(self):
        for ttl in (timedelta(0), timedelta(days=-1), timedelta(days=31)):
            with self.assertRaises(ProposalError):
                approve(self.doc, "synthetic-reviewer", NOW, ttl=ttl)
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        approved["approvals"][0]["expires_at"] = (NOW + timedelta(days=365)).isoformat()
        self.assertTrue(validate_proposal(approved))

    def test_rejection_on_current_hash_blocks(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        approved["approvals"].append({**approved["approvals"][0], "reviewer": "other-reviewer", "decision": "rejected"})
        self.assertIsNone(check_approval(approved, NOW)[0])

    def test_stale_evidence_blocks_approval(self):
        with self.assertRaises(ProposalError):
            approve(self.doc, "synthetic-reviewer", NOW + timedelta(days=120))
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        self.assertIsNone(check_approval(approved, NOW + timedelta(days=100))[0])

    def test_future_evidence_blocks_approval(self):
        with self.assertRaises(ProposalError):
            approve(self.doc, "synthetic-reviewer", NOW - timedelta(days=30))

    def test_naive_now_refused(self):
        with self.assertRaises(ProposalError):
            approve(self.doc, "synthetic-reviewer", datetime(2026, 12, 6, 12, 0))
        self.assertIsNone(check_approval(self.doc, datetime(2026, 12, 6, 12, 0))[0])

    def test_approve_does_not_mutate_input(self):
        before = copy.deepcopy(self.doc)
        approve(self.doc, "synthetic-reviewer", NOW)
        self.assertEqual(before, self.doc)

    def test_approve_invalid_proposal_refused(self):
        self.doc["claims"][0]["evidence_refs"] = ["ev-missing"]
        with self.assertRaises(ProposalError):
            approve(self.doc, "synthetic-reviewer", NOW)

    def test_approval_extra_field_rejected(self):
        approved = approve(self.doc, "synthetic-reviewer", NOW)
        approved["approvals"][0]["ticket_state"] = "ok"
        self.assertTrue(validate_proposal(approved))


class LifecycleTests(unittest.TestCase):
    def test_fixture_valid(self):
        self.assertEqual(validate_lifecycle(load("content-lifecycle.synthetic.json"), NOW), [])

    def test_states_have_no_publish_meaning(self):
        self.assertEqual(STATES, ("draft", "in_review", "approved", "ready_to_publish"))
        for banned in ("published", "sent", "scheduled", "posted"):
            self.assertNotIn(banned, STATES)

    def test_happy_path(self):
        rec = to_approved()
        rec = transition(rec, "ready_to_publish", "synthetic-author", NOW + timedelta(hours=1))
        self.assertEqual(rec["state"], "ready_to_publish")
        self.assertEqual([h["to_state"] for h in rec["history"]], ["in_review", "approved", "ready_to_publish"])
        self.assertEqual(validate_lifecycle(rec, NOW + timedelta(hours=1)), [])

    def test_skipped_transitions_rejected(self):
        rec = fresh_record()
        for target in ("approved", "ready_to_publish", "draft"):
            with self.assertRaises(LifecycleError, msg=target):
                transition(rec, target, "synthetic-author", NOW)
        in_review = transition(rec, "in_review", "synthetic-author", NOW)
        with self.assertRaises(LifecycleError):
            transition(in_review, "ready_to_publish", "synthetic-author", NOW)

    def test_unknown_or_published_target_rejected(self):
        rec = to_approved()
        for target in ("published", "sent", "scheduled", "Published", " ready_to_publish", "READY_TO_PUBLISH",
                       "ready_to_publish​", "", None, 3):
            with self.assertRaises(LifecycleError, msg=repr(target)):
                transition(rec, target, "synthetic-reviewer", NOW)

    def test_approved_without_approval_rejected(self):
        rec = fresh_record()
        rec = transition(rec, "in_review", "synthetic-author", NOW)
        with self.assertRaises(LifecycleError):
            transition(rec, "approved", "synthetic-reviewer", NOW)

    def test_approval_for_older_hash_rejected(self):
        rec = to_approved()
        rec["proposal"]["body"] += " Late edit."
        self.assertTrue(validate_lifecycle(rec, NOW))
        with self.assertRaises(LifecycleError):
            transition(rec, "ready_to_publish", "synthetic-author", NOW)

    def test_approval_for_older_hash_rejected_at_review_gate(self):
        rec = fresh_record()
        rec["proposal"] = approve(rec["proposal"], "synthetic-reviewer", NOW)
        rec = transition(rec, "in_review", "synthetic-author", NOW)
        rec["proposal"]["body"] += " Edited after approval."
        with self.assertRaises(LifecycleError):
            transition(rec, "approved", "synthetic-reviewer", NOW)

    def test_expired_approval_blocks_ready(self):
        rec = to_approved()
        with self.assertRaises(LifecycleError):
            transition(rec, "ready_to_publish", "synthetic-author", NOW + timedelta(days=8))
        self.assertTrue(validate_lifecycle(rec, NOW + timedelta(days=8)))

    def test_expired_approval_still_allows_return_to_draft(self):
        rec = to_approved()
        rec = transition(rec, "draft", "synthetic-author", NOW + timedelta(days=30))
        self.assertEqual(rec["state"], "draft")

    def test_only_approving_reviewer_records_approved(self):
        rec = fresh_record()
        rec = transition(rec, "in_review", "synthetic-author", NOW)
        rec["proposal"] = approve(rec["proposal"], "synthetic-reviewer", NOW)
        for actor in ("synthetic-author", "someone-else", "Synthetic-Reviewer", "synthetic-reviewer "):
            with self.assertRaises(LifecycleError, msg=actor):
                transition(rec, "approved", actor, NOW)

    def test_edit_returns_to_draft_and_old_approval_unusable(self):
        rec = to_approved()
        edited = copy.deepcopy(rec["proposal"])
        edited["body"] += " Another sentence."
        rec2 = edit_proposal(rec, edited, "synthetic-author", NOW)
        self.assertEqual(rec2["state"], "draft")
        rec2 = transition(rec2, "in_review", "synthetic-author", NOW)
        with self.assertRaises(LifecycleError):
            transition(rec2, "approved", "synthetic-reviewer", NOW)

    def test_noop_edit_keeps_state(self):
        rec = to_approved()
        same = copy.deepcopy(rec["proposal"])
        self.assertEqual(edit_proposal(rec, same, "synthetic-author", NOW)["state"], "approved")

    def test_edit_invalid_proposal_refused(self):
        rec = to_approved()
        bad = copy.deepcopy(rec["proposal"])
        bad["claims"][0]["evidence_refs"] = ["nope"]
        with self.assertRaises(LifecycleError):
            edit_proposal(rec, bad, "synthetic-author", NOW)

    def test_state_string_variants_invalid_in_record(self):
        for variant in ("Approved", " approved", "APPROVED", "approved\n", "published", "Sent", "scheduled", "ready-to-publish"):
            rec = load("content-lifecycle.synthetic.json")
            rec["state"] = variant
            self.assertTrue(validate_lifecycle(rec, NOW), variant)

    def test_nested_published_state_in_record_rejected(self):
        for place in ("record", "proposal", "history", "evidence"):
            rec = load("content-lifecycle.synthetic.json")
            target = {"record": rec, "proposal": rec["proposal"], "history": rec["history"][0],
                      "evidence": rec["proposal"]["evidence"][0]["source"]}[place]
            target["note"] = " Published "
            errors = validate_lifecycle(rec, NOW)
            self.assertTrue(any("draft-first" in e for e in errors), place)

    def test_history_with_published_target_rejected(self):
        rec = load("content-lifecycle.synthetic.json")
        rec["history"].append({**rec["history"][-1], "from_state": "approved", "to_state": "published"})
        rec["state"] = "published"
        self.assertTrue(validate_lifecycle(rec, NOW))

    def test_history_must_chain_from_draft(self):
        rec = load("content-lifecycle.synthetic.json")
        rec["history"][0]["from_state"] = "in_review"
        self.assertTrue(validate_lifecycle(rec, NOW))
        rec = load("content-lifecycle.synthetic.json")
        del rec["history"][0]
        self.assertTrue(validate_lifecycle(rec, NOW))

    def test_history_skip_rejected(self):
        rec = load("content-lifecycle.synthetic.json")
        rec["history"][0]["to_state"] = "approved"
        self.assertTrue(validate_lifecycle(rec, NOW))

    def test_state_must_match_history(self):
        rec = load("content-lifecycle.synthetic.json")
        rec["state"] = "ready_to_publish"
        self.assertTrue(validate_lifecycle(rec, NOW))

    def test_forged_state_without_approval_rejected(self):
        rec = fresh_record()
        rec["state"] = "approved"
        rec["history"] = [{"from_state": "draft", "to_state": "in_review", "actor": "synthetic-author", "at": NOW.isoformat(), "content_hash": content_hash(rec["proposal"])},
                          {"from_state": "in_review", "to_state": "approved", "actor": "synthetic-reviewer", "at": NOW.isoformat(), "content_hash": content_hash(rec["proposal"])}]
        self.assertTrue(any("without valid approval" in e for e in validate_lifecycle(rec, NOW)))

    def test_history_actor_variants_rejected(self):
        for actor in ("Synthetic-Author", "synthetic-author ", "synthetіc-author"):
            rec = load("content-lifecycle.synthetic.json")
            rec["history"][0]["actor"] = actor
            self.assertTrue(validate_lifecycle(rec, NOW), repr(actor))

    def test_extra_fields_rejected(self):
        rec = load("content-lifecycle.synthetic.json")
        rec["channel_api_token"] = "x"
        self.assertTrue(validate_lifecycle(rec, NOW))
        rec = load("content-lifecycle.synthetic.json")
        rec["history"][0]["extra"] = 1
        self.assertTrue(validate_lifecycle(rec, NOW))

    def test_non_object_inputs_do_not_raise(self):
        for bad in (None, [], "x", {"schema_version": "1.0"}):
            self.assertTrue(validate_lifecycle(bad, NOW))
        rec = load("content-lifecycle.synthetic.json")
        rec["history"] = "x"
        self.assertTrue(validate_lifecycle(rec, NOW))

    def test_transition_does_not_mutate_input(self):
        rec = fresh_record()
        before = copy.deepcopy(rec)
        transition(rec, "in_review", "synthetic-author", NOW)
        self.assertEqual(before, rec)

    def test_transition_actor_must_be_canonical(self):
        for actor in ("Synthetic-Author", " ", "synthetіc-author", None):
            with self.assertRaises(LifecycleError, msg=repr(actor)):
                transition(fresh_record(), "in_review", actor, NOW)


class ChannelRuleTests(unittest.TestCase):
    def proposal(self, channel):
        doc = load("content-proposal.synthetic.json")
        doc["channel"] = channel
        return doc

    def test_fixture_meets_linkedin_rules(self):
        self.assertEqual(channel_problems(self.proposal("linkedin")), [])

    def test_linkedin_length_limit(self):
        doc = self.proposal("linkedin")
        doc["body"] = "x" * (CHANNEL_RULES["linkedin"]["max_body"] + 1)
        self.assertTrue(any("exceeds" in p for p in channel_problems(doc)))
        doc["body"] = "x" * CHANNEL_RULES["linkedin"]["max_body"]
        self.assertEqual(channel_problems(doc), [])

    def test_missing_or_blank_disclosure_rejected(self):
        doc = self.proposal("linkedin")
        del doc["disclosures"]["ai_assistance"]
        self.assertTrue(any("ai_assistance" in p for p in channel_problems(doc)))
        doc["disclosures"]["ai_assistance"] = "   "
        self.assertTrue(any("ai_assistance" in p for p in channel_problems(doc)))

    def test_blog_needs_title_and_affiliation(self):
        problems = channel_problems(self.proposal("blog"))
        self.assertTrue(any("title required" in p for p in problems))
        self.assertTrue(any("affiliation" in p for p in problems))
        doc = self.proposal("blog")
        doc["title"] = "t" * 121
        doc["disclosures"]["affiliation"] = "None."
        self.assertTrue(any("title exceeds" in p for p in channel_problems(doc)))
        doc["title"] = "A synthetic title"
        self.assertEqual(channel_problems(doc), [])

    def test_newsletter_needs_sender_identity_and_unsubscribe(self):
        doc = self.proposal("newsletter")
        doc["title"] = "Subject"
        problems = channel_problems(doc)
        self.assertTrue(any("sender_identity" in p for p in problems))
        self.assertTrue(any("unsubscribe_footer_text" in p for p in problems))

    def test_unknown_channel(self):
        self.assertTrue(channel_problems({"channel": "mastodon"}))
        self.assertTrue(channel_problems({"channel": "LinkedIn"}))

    def test_channel_rules_enforced_on_review_transition(self):
        doc = self.proposal("linkedin")
        doc["body"] = "Synthetic. " + "x" * 3000 + " reduced review time by 30 percent. covered 120 teams"
        with self.assertRaises(LifecycleError):
            transition(fresh_record(doc), "in_review", "synthetic-author", NOW)

    def test_channel_rules_enforced_on_approved_state(self):
        rec = to_approved()
        rec["proposal"]["disclosures"] = {"ai_assistance": " "}
        self.assertTrue(validate_lifecycle(rec, NOW))

    def test_draft_may_violate_channel_rules(self):
        doc = self.proposal("blog")
        self.assertEqual(validate_lifecycle(fresh_record(doc), NOW), [])


if __name__ == "__main__":
    unittest.main()
