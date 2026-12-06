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
        with self.assertRaisesRegex(ProposalError, "timezone-aware"):
            check_approval(self.doc, datetime(2026, 12, 6, 12, 0))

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
        rec = transition(rec, "ready_to_publish", "synthetic-reviewer", NOW + timedelta(hours=1))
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


def rejection(base, **over):
    entry = {**base, "reviewer": "other-reviewer", "decision": "rejected"}
    entry.update(over)
    return entry


class EditProposalReviewTests(unittest.TestCase):
    def test_non_dict_doc_raises_lifecycle_error(self):
        prop = load("content-proposal.synthetic.json")
        for bad in (None, [], "x", 3):
            with self.assertRaises(LifecycleError, msg=repr(bad)):
                edit_proposal(bad, prop, "synthetic-author", NOW)

    def test_invalid_doc_raises_lifecycle_error(self):
        rec = to_approved()
        rec["state"] = "published"
        with self.assertRaises(LifecycleError):
            edit_proposal(rec, rec["proposal"], "synthetic-author", NOW)
        with self.assertRaises(LifecycleError):
            edit_proposal(to_approved(), None, "synthetic-author", NOW)

    def test_approvals_block_change_drops_to_draft_with_history(self):
        rec = to_approved()
        for field, value in (("expires_at", (NOW + timedelta(days=9)).isoformat()), ("reviewer", "another-reviewer"),
                             ("content_hash", "f" * 64)):
            new = copy.deepcopy(rec["proposal"])
            new["approvals"][0][field] = value
            out = edit_proposal(rec, new, "synthetic-author", NOW)
            self.assertEqual(out["state"], "draft", field)
            self.assertEqual(out["history"][-1]["to_state"], "draft", field)
            self.assertEqual(len(out["history"]), len(rec["history"]) + 1)

    def test_approvals_removed_or_expired_drops_to_draft(self):
        rec = to_approved()
        new = copy.deepcopy(rec["proposal"])
        new["approvals"] = []
        self.assertEqual(edit_proposal(rec, new, "synthetic-author", NOW)["state"], "draft")
        later = NOW + timedelta(days=8)
        same = copy.deepcopy(rec["proposal"])
        out = edit_proposal(rec, same, "synthetic-author", later)
        self.assertEqual(out["state"], "draft")

    def test_in_review_approvals_change_drops_to_draft(self):
        rec = transition(fresh_record(), "in_review", "synthetic-author", NOW)
        new = approve(rec["proposal"], "synthetic-reviewer", NOW)
        self.assertEqual(edit_proposal(rec, new, "synthetic-author", NOW)["state"], "draft")


class HistoryReviewTests(unittest.TestCase):
    def setUp(self):
        self.rec = load("content-lifecycle.synthetic.json")

    def errs(self):
        return validate_lifecycle(self.rec, NOW)

    def test_baseline(self):
        self.assertEqual(self.errs(), [])

    def test_malformed_entry_hash(self):
        for bad in ("xyz", "A" * 64, None, 5):
            rec = load("content-lifecycle.synthetic.json")
            rec["history"][0]["content_hash"] = bad
            self.assertTrue(validate_lifecycle(rec, NOW), repr(bad))

    def test_hash_must_carry_through_forward_transitions(self):
        self.rec["history"][1]["content_hash"] = "0" * 64
        self.assertTrue(any("differs from previous" in e for e in self.errs()))

    def test_approved_actor_must_be_approving_reviewer(self):
        self.rec["history"][1]["actor"] = "other-reviewer"
        self.assertTrue(any("not an approving reviewer" in e for e in self.errs()))

    def test_approved_actor_cannot_be_author_or_alias(self):
        for actor in ("synthetic-author", "synthetic.author", "synthetic_author"):
            rec = load("content-lifecycle.synthetic.json")
            rec["history"][1]["actor"] = actor
            self.assertTrue(any("author cannot approve" in e for e in validate_lifecycle(rec, NOW)), actor)

    def test_timestamps_non_decreasing(self):
        self.rec["history"][1]["at"] = "2026-12-06T10:00:00+00:00"
        self.assertTrue(any("backwards" in e for e in self.errs()))

    def test_timestamps_not_in_future(self):
        errors = validate_lifecycle(self.rec, NOW - timedelta(minutes=30))
        self.assertTrue(any("in the future" in e for e in errors))

    def test_approved_entry_not_before_approval_time(self):
        self.rec["history"][1]["at"] = "2026-12-06T11:30:00+00:00"
        self.assertTrue(any("before the approval time" in e for e in self.errs()))

    def test_state_without_approved_entry(self):
        self.rec["history"] = self.rec["history"][:1]
        self.rec["history"][0]["to_state"] = "in_review"
        self.assertTrue(self.errs())

    def test_non_string_states_do_not_raise(self):
        for value in (["draft"], {"a": 1}, 3, None):
            rec = load("content-lifecycle.synthetic.json")
            rec["history"][0]["from_state"] = value
            rec["history"][1]["to_state"] = value
            errors = validate_lifecycle(rec, NOW)
            self.assertTrue(errors and all(isinstance(e, str) for e in errors), repr(value))
        for value in (["approved"], {"a": 1}):
            rec = load("content-lifecycle.synthetic.json")
            rec["state"] = value
            self.assertTrue(validate_lifecycle(rec, NOW))
        self.assertTrue(channel_problems({"channel": ["x"]}))
        self.assertTrue(channel_problems(None))


class ReadyActorTests(unittest.TestCase):
    def test_ready_requires_approving_reviewer(self):
        later = NOW + timedelta(hours=1)
        for actor in ("synthetic-author", "synthetic.author", "someone-else", "Synthetic-Reviewer"):
            with self.assertRaises(LifecycleError, msg=actor):
                transition(to_approved(), "ready_to_publish", actor, later)
        out = transition(to_approved(), "ready_to_publish", "synthetic-reviewer", later)
        self.assertEqual(out["state"], "ready_to_publish")

    def test_forged_ready_entry_by_author_rejected(self):
        rec = transition(to_approved(), "ready_to_publish", "synthetic-reviewer", NOW)
        rec["history"][-1]["actor"] = "synthetic-author"
        self.assertTrue(validate_lifecycle(rec, NOW))


class IdAliasReviewTests(unittest.TestCase):
    def test_edge_separators_forbidden(self):
        doc = load("content-proposal.synthetic.json")
        for bad in ("synthetic-author-", "-synthetic", ".ab", "ab.", "ab_", "_ab", "a"):
            d = copy.deepcopy(doc)
            d["author"] = bad
            self.assertTrue(any("author" in e for e in validate_proposal(d)), bad)

    def test_alias_of_author_cannot_approve(self):
        doc = load("content-proposal.synthetic.json")
        for reviewer in ("synthetic_author", "synthetic.author", "synthetic--author", "synthetic-.author"):
            with self.assertRaises(ProposalError, msg=reviewer):
                approve(doc, reviewer, NOW)

    def test_recorded_alias_approval_rejected(self):
        approved = approve(load("content-proposal.synthetic.json"), "synthetic-reviewer", NOW)
        approved["approvals"][0]["reviewer"] = "synthetic.author"
        self.assertTrue(any("self-approval" in e for e in validate_proposal(approved)))


class StateWordReviewTests(unittest.TestCase):
    def test_words_in_state_like_fields_flagged(self):
        for text in ("This was published yesterday", "Ready-to-publish", "already SENT", "scheduled for Monday"):
            doc = load("content-proposal.synthetic.json")
            doc["disclosures"]["ai_assistance"] = text
            self.assertTrue(any("draft-first" in e for e in validate_proposal(doc)), text)
        doc = load("content-proposal.synthetic.json")
        doc["claims"][0]["review_status"] = "ready to publish"
        self.assertTrue(any("draft-first" in e for e in validate_proposal(doc)))

    def test_body_text_not_word_scanned(self):
        doc = load("content-proposal.synthetic.json")
        doc["body"] += " Last year we published a fictional report."
        self.assertEqual(validate_proposal(doc), [])


class ApprovalSelectionReviewTests(unittest.TestCase):
    def setUp(self):
        self.base = approve(load("content-proposal.synthetic.json"), "synthetic-reviewer", NOW)
        self.entry = self.base["approvals"][0]

    def test_expired_rejection_does_not_block(self):
        self.base["approvals"].append(rejection(self.entry, approved_at=(NOW - timedelta(days=10)).isoformat(),
                                                expires_at=(NOW - timedelta(days=3)).isoformat()))
        self.assertIsNotNone(check_approval(self.base, NOW)[0])

    def test_live_rejection_blocks_and_blocks_new_approve(self):
        self.base["approvals"].append(rejection(self.entry))
        self.assertIsNone(check_approval(self.base, NOW)[0])
        with self.assertRaises(ProposalError):
            approve(self.base, "third-reviewer", NOW)

    def test_new_approve_allowed_after_rejection_expires(self):
        rejected = copy.deepcopy(self.base)
        rejected["approvals"] = [rejection(self.entry, expires_at=(NOW + timedelta(days=1)).isoformat())]
        out = approve(rejected, "third-reviewer", NOW + timedelta(days=2))
        self.assertEqual(out["approvals"][-1]["reviewer"], "third-reviewer")

    def test_expired_approval_does_not_mask_valid_one(self):
        expired = {**self.entry, "reviewer": "old-reviewer", "approved_at": (NOW - timedelta(days=10)).isoformat(),
                   "expires_at": (NOW - timedelta(days=3)).isoformat()}
        for order in ([expired, self.entry], [self.entry, expired]):
            doc = copy.deepcopy(self.base)
            doc["approvals"] = copy.deepcopy(order)
            approval, reasons = check_approval(doc, NOW)
            self.assertEqual((approval["reviewer"], reasons), ("synthetic-reviewer", []))

    def test_earliest_valid_chosen_deterministically(self):
        later = {**self.entry, "reviewer": "later-reviewer", "approved_at": (NOW + timedelta(minutes=10)).isoformat(),
                 "expires_at": (NOW + timedelta(days=2)).isoformat()}
        for order in ([later, self.entry], [self.entry, later]):
            doc = copy.deepcopy(self.base)
            doc["approvals"] = copy.deepcopy(order)
            self.assertEqual(check_approval(doc, NOW + timedelta(hours=1))[0]["reviewer"], "synthetic-reviewer")

    def test_transition_accepts_any_valid_approvals_reviewer(self):
        rec = transition(fresh_record(), "in_review", "synthetic-author", NOW)
        two = copy.deepcopy(self.base)
        two["approvals"].append({**self.entry, "reviewer": "second-reviewer"})
        rec["proposal"] = two
        for reviewer in ("synthetic-reviewer", "second-reviewer"):
            self.assertEqual(transition(rec, "approved", reviewer, NOW)["state"], "approved")
        with self.assertRaises(LifecycleError):
            transition(rec, "approved", "third-reviewer", NOW)


class TypeReviewTests(unittest.TestCase):
    def test_proposal_functions_reject_wrong_types(self):
        doc = load("content-proposal.synthetic.json")
        for bad_doc in (None, [], "x"):
            with self.assertRaises(ProposalError):
                approve(bad_doc, "synthetic-reviewer", NOW)
        for bad_now in (None, "2026-12-06T12:00:00Z", 5):
            with self.assertRaisesRegex(ProposalError, "datetime"):
                approve(doc, "synthetic-reviewer", bad_now)
            with self.assertRaisesRegex(ProposalError, "datetime"):
                check_approval(doc, bad_now)
        for bad_ttl in (3, "7", None, 7.0):
            with self.assertRaisesRegex(ProposalError, "ttl"):
                approve(doc, "synthetic-reviewer", NOW, ttl=bad_ttl)
        with self.assertRaisesRegex(ProposalError, "timezone-aware"):
            approve(doc, "synthetic-reviewer", datetime(2026, 12, 6))

    def test_lifecycle_functions_reject_wrong_types(self):
        rec = fresh_record()
        prop = load("content-proposal.synthetic.json")
        for bad_now in (None, "now", 5):
            for call in (lambda n: transition(rec, "in_review", "synthetic-author", n),
                         lambda n: edit_proposal(rec, prop, "synthetic-author", n),
                         lambda n: validate_lifecycle(rec, n)):
                with self.assertRaisesRegex(LifecycleError, "datetime"):
                    call(bad_now)
        naive = datetime(2026, 12, 6)
        with self.assertRaisesRegex(LifecycleError, "timezone-aware"):
            transition(rec, "in_review", "synthetic-author", naive)
        for bad in (None, [], "x"):
            with self.assertRaises(LifecycleError):
                transition(bad, "in_review", "synthetic-author", NOW)
            with self.assertRaises(LifecycleError):
                edit_proposal(bad, prop, "synthetic-author", NOW)


class StrictTimestampReviewTests(unittest.TestCase):
    BAD = ("2026-11-20T09:00:00z", "20261120T090000Z", "2026-11-20T09:00:00", "2026-11-20 09:00:00Z",
           "2026-11-20", "2026-11-20T09:00Z", "2026-11-20T09:00:00+0000", "2026-11-20T09:00:00Z\n",
           "２026-11-20T09:00:00Z", "2026-11-20T09:00:00.1234567Z")

    def test_tool_rejects_loose_forms(self):
        for bad in self.BAD:
            doc = load("content-proposal.synthetic.json")
            doc["evidence"][0]["retrieved_at"] = bad
            self.assertTrue(any("retrieved_at" in e for e in validate_proposal(doc)), repr(bad))

    def test_tool_accepts_strict_forms(self):
        for good in ("2026-11-20T09:00:00Z", "2026-11-20T09:00:00+02:00", "2026-11-20T09:00:00.123456-05:00"):
            doc = load("content-proposal.synthetic.json")
            doc["evidence"][0]["retrieved_at"] = good
            self.assertEqual(validate_proposal(doc), [], good)

    def test_history_at_strict(self):
        rec = load("content-lifecycle.synthetic.json")
        rec["history"][0]["at"] = "2026-12-06T11:00:00z"
        self.assertTrue(validate_lifecycle(rec, NOW))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schema_agrees_with_tool(self):
        validator = jsonschema.Draft202012Validator(schema("content-proposal.schema.json"))
        for bad in [b for b in self.BAD if not b.endswith("\n") and not b.endswith("567Z")]:
            doc = load("content-proposal.synthetic.json")
            doc["evidence"][0]["retrieved_at"] = bad
            self.assertFalse(validator.is_valid(doc), repr(bad))
        doc = load("content-proposal.synthetic.json")
        doc["evidence"][0]["retrieved_at"] = "2026-11-20T09:00:00.5+02:00"
        self.assertTrue(validator.is_valid(doc))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_lifecycle_schema_embedded_proposal_strict(self):
        validator = jsonschema.Draft202012Validator(schema("content-lifecycle.schema.json"))
        rec = load("content-lifecycle.synthetic.json")
        rec["proposal"]["surprise"] = 1
        self.assertFalse(validator.is_valid(rec))
        for key in ("schema_version", "synthetic", "live_evidence"):
            rec = load("content-lifecycle.synthetic.json")
            del rec["proposal"][key]
            self.assertFalse(validator.is_valid(rec), key)
        rec = load("content-lifecycle.synthetic.json")
        rec["history"][0]["at"] = "2026-12-06T11:00:00z"
        self.assertFalse(validator.is_valid(rec))


if __name__ == "__main__":
    unittest.main()
