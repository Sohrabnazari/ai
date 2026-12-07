#!/usr/bin/env python3
"""Offline tests for N5 job evaluation / application preparation and N6 application CRM. Synthetic data only.

Regenerate fixtures with: WRITE_FIXTURES=1 python3 -m unittest tests.platform.test_n5_n6_contracts
"""
import copy
import importlib.util
import json
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "tests/platform/fixtures"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"tools/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


je = load("job_evaluation")
crm = load("application_crm")
jobs = load("career_jobs")
visibility = load("personal_visibility_v4_v11_v14")

try:
    import jsonschema
except ImportError:
    jsonschema = None

REGISTRY = {"sources": [{"source_id": "src-board", "kind": "job_board", "base_url": "https://jobs.example.test",
                         "collection": "fixture"}]}
RAW = {"source_id": "src-board", "source_url": "https://jobs.example.test/p/1", "company": "Example Co",
       "role_title": "Platform Engineer", "description": "Build Python and Postgres services. Kubernetes a plus."}
PROFILE = {"profile_id": "profile-synthetic", "claims": [
    {"claim_id": "skill-python", "kind": "skill", "text": "Python", "employer": None, "start": None, "end": None,
     "evidence_ref": "ev-1", "verified": True},
    {"claim_id": "skill-postgres", "kind": "skill", "text": "PostgreSQL and Postgres tuning", "employer": None,
     "start": None, "end": None, "evidence_ref": "ev-2", "verified": True},
    {"claim_id": "job-acme", "kind": "employment", "text": "Platform engineer building data services",
     "employer": "Acme Synthetic Ltd", "start": "2020-01", "end": "2023-06", "evidence_ref": "ev-3", "verified": True},
    {"claim_id": "ach-latency", "kind": "achievement", "text": "Cut query latency by a measured 30 percent",
     "employer": "Acme Synthetic Ltd", "start": "2022-01", "end": "2022-12", "evidence_ref": "ev-4", "verified": True},
]}
CRITERIA = [
    {"criterion_id": "python", "description": "Python experience", "weight": 3, "keywords": ["python"], "claim_kinds": ["skill", "employment"]},
    {"criterion_id": "postgres", "description": "Postgres experience", "weight": 2, "keywords": ["postgres", "postgresql"], "claim_kinds": ["skill"]},
    {"criterion_id": "kubernetes", "description": "Kubernetes experience", "weight": 1, "keywords": ["kubernetes"], "claim_kinds": ["skill", "employment"]},
]
H = {"type": "human", "id": "synthetic-owner"}
T = {"type": "tool", "id": "crm-tool"}


def job_record():
    return jobs.import_job(RAW, REGISTRY, "2026-01-01T00:00:00Z")


def build_evaluation():
    return je.evaluate_job(job_record(), PROFILE, CRITERIA, "eval-1")


def build_bundle():
    ev = build_evaluation()
    prep = je.prepare_application(ev, PROFILE, ["job-acme", "skill-python", "ach-latency"], "prep-1")
    approved = je.approve_preparation(prep, ev, PROFILE, "synthetic-owner", "human", "2026-01-02T00:00:00Z", {"synthetic-owner"})
    return {"schema_version": "1.0", "synthetic": True, "live_evidence": False, "profile": copy.deepcopy(PROFILE),
            "job": {"job_id": ev["job_id"], "content_sha256": ev["job_content_sha256"]}, "evaluation": ev, "preparation": approved}


def build_applications():
    jid = job_record()["opportunity"]["job_id"]
    a = crm.new_record("app-1", jid, "Example Co", "Platform Engineer", "2026-01-01T00:00:00Z", T)
    for to, at in (("applied_by_human", "2026-01-03T00:00:00Z"), ("screening", "2026-01-10T00:00:00Z"),
                   ("interview", "2026-01-17T00:00:00Z")):
        a = crm.transition(a, to, H, at, "human_attestation")
    a = crm.add_feedback(a, "fb-1", "2026-01-18", "interview", "synthetic_fixture", "synthetic-note-1", "Synthetic feedback: structured round")
    b = crm.new_record("app-2", "job_" + "b" * 16, "Other Co", "Frontend Engineer", "2026-01-02T00:00:00Z", T)
    b = crm.transition(b, "applied_by_human", H, "2026-01-04T00:00:00Z", "human_attestation")
    b = crm.transition(b, "rejected", H, "2026-01-20T00:00:00Z", "human_attestation")
    c = crm.new_record("app-3", "job_" + "c" * 16, "Third Co", "Backend Engineer", "2026-01-05T00:00:00Z", T)
    return [a, b, c]


def build_crm_doc():
    apps = build_applications()
    return {"schema_version": "1.0", "synthetic": True, "live_evidence": False, "applications": apps,
            "summary": crm.compute_analytics(apps)}


def build_fixtures():
    return {"n5-job-evaluation.json": build_bundle(), "n6-application-crm.json": build_crm_doc()}


def dump(obj):
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def has(errors, text):
    return any(text in e for e in errors)


class FixtureTests(unittest.TestCase):
    def test_fixtures_match_generators(self):
        built = build_fixtures()
        if os.environ.get("WRITE_FIXTURES"):
            for name, obj in built.items():
                (FIX / name).write_text(dump(obj), encoding="utf-8")
        for name, obj in built.items():
            self.assertEqual((FIX / name).read_text(encoding="utf-8"), dump(obj), name)

    def test_fixtures_validate(self):
        self.assertEqual(je.validate_bundle(json.loads((FIX / "n5-job-evaluation.json").read_text()), allowed_approvers={"synthetic-owner"}), [])
        self.assertEqual(crm.validate_crm_document(json.loads((FIX / "n6-application-crm.json").read_text())), [])

    @unittest.skipUnless(jsonschema, "jsonschema not installed")
    def test_schemas(self):
        for fixture, schema in (("n5-job-evaluation.json", "job-evaluation.schema.json"),
                                ("n6-application-crm.json", "application-crm.schema.json")):
            s = json.loads((ROOT / "schemas" / schema).read_text())
            jsonschema.Draft202012Validator.check_schema(s)
            jsonschema.validate(json.loads((FIX / fixture).read_text()), s)

    @unittest.skipUnless(jsonschema, "jsonschema not installed")
    def test_schema_rejects_unknown_and_bad_state(self):
        s = json.loads((ROOT / "schemas/application-crm.schema.json").read_text())
        doc = build_crm_doc()
        doc["applications"][0]["extra"] = 1
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(doc, s)
        doc = build_crm_doc()
        doc["applications"][0]["state"] = "submitted"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(doc, s)


class EvaluationTests(unittest.TestCase):
    def test_scores_with_explicit_criteria_and_evidence(self):
        ev = build_evaluation()
        self.assertEqual(ev["score"], {"numerator": 5, "denominator": 6, "percent": 83.3})
        by = {r["criterion_id"]: r for r in ev["results"]}
        self.assertEqual(by["python"]["evidence_refs"], ["skill-python"])
        self.assertEqual(by["postgres"]["evidence_refs"], ["skill-postgres"])
        self.assertEqual(by["kubernetes"], {"criterion_id": "kubernetes", "weight": 1, "met": False, "evidence_refs": []})
        self.assertEqual(ev["decision"], "not_decided")
        self.assertEqual(je.validate_evaluation(ev, PROFILE), [])

    def test_forged_score_and_results_rejected(self):
        ev = build_evaluation()
        forged = copy.deepcopy(ev)
        forged["score"] = {"numerator": 6, "denominator": 6, "percent": 100.0}
        self.assertTrue(has(je.validate_evaluation(forged, PROFILE), "score does not match"))
        forged = copy.deepcopy(ev)
        forged["results"][2]["met"] = True
        forged["results"][2]["evidence_refs"] = ["skill-python"]
        self.assertTrue(has(je.validate_evaluation(forged, PROFILE), "results do not match"))

    def test_decision_cannot_be_set_by_tool(self):
        ev = build_evaluation()
        ev["decision"] = "approved"
        self.assertTrue(has(je.validate_evaluation(ev, PROFILE), "not_decided"))

    def test_stale_profile_hash(self):
        ev = build_evaluation()
        profile = copy.deepcopy(PROFILE)
        profile["claims"][0]["evidence_ref"] = "ev-changed"
        self.assertTrue(has(je.validate_evaluation(ev, profile), "profile_sha256"))

    def test_unverified_claim_rejected(self):
        profile = copy.deepcopy(PROFILE)
        profile["claims"][0]["verified"] = False
        self.assertTrue(has(je.validate_profile(profile), "verified"))

    def test_case_varied_and_lookalike_ids_rejected(self):
        for bad in ("Skill-Python", "SKILL-PYTHON", "skill-pythоn", "ｓkill-python", "skill-python\n", " skill-python"):
            profile = copy.deepcopy(PROFILE)
            profile["claims"][0]["claim_id"] = bad
            self.assertTrue(has(je.validate_profile(profile), "claim_id"), repr(bad))
        # selecting by a case-varied id is refused: exact match only
        ev = build_evaluation()
        for bad in ("SKILL-PYTHON", "skill-pythоn", "Skill-Python"):
            with self.assertRaises(je.EvaluationError):
                je.prepare_application(ev, PROFILE, [bad], "prep-x")

    def test_duplicate_ids_after_normalization(self):
        profile = copy.deepcopy(PROFILE)
        profile["claims"][1]["claim_id"] = "skill-python"
        self.assertTrue(has(je.validate_profile(profile), "duplicate id"))
        crit = copy.deepcopy(CRITERIA)
        crit[1]["criterion_id"] = "python"
        self.assertTrue(has(je.validate_criteria(crit), "duplicate id"))

    def test_lookalike_keyword_text_does_not_match(self):
        profile = copy.deepcopy(PROFILE)
        profile["claims"][0]["text"] = "Pythоn"  # Cyrillic o
        results, _ = je._score_results(profile, CRITERIA[:1])
        self.assertNotIn("skill-python", results[0]["evidence_refs"])
        self.assertFalse(results[0]["met"])

    def test_unknown_fields_rejected(self):
        ev = build_evaluation()
        ev["extra"] = 1
        self.assertTrue(has(je.validate_evaluation(ev, PROFILE), "unknown key 'extra'"))
        profile = copy.deepcopy(PROFILE)
        profile["claims"][0]["salary"] = 1
        self.assertTrue(has(je.validate_profile(profile), "unknown key 'salary'"))
        crit = copy.deepcopy(CRITERIA)
        crit[0]["boost"] = 1
        self.assertTrue(has(je.validate_criteria(crit), "unknown key 'boost'"))

    def test_bad_job_record_rejected(self):
        rec = job_record()
        rec["submission_state"] = "submitted"
        with self.assertRaises(je.EvaluationError):
            je.evaluate_job(rec, PROFILE, CRITERIA, "eval-1")


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.ev = build_evaluation()
        self.prep = je.prepare_application(self.ev, PROFILE, ["ach-latency", "skill-python"], "prep-1")

    def check(self, prep):
        return je.validate_preparation(prep, self.ev, PROFILE)

    def test_valid_draft_reorders_only(self):
        self.assertEqual(self.check(self.prep), [])
        self.assertEqual(self.prep["state"], "draft")
        self.assertEqual(self.prep["submission_state"], "not_submitted")
        self.assertEqual(self.prep["selected_claim_ids"], ["ach-latency", "skill-python"])

    def test_unknown_claim_cannot_be_selected(self):
        with self.assertRaises(je.EvaluationError):
            je.prepare_application(self.ev, PROFILE, ["skill-rust"], "prep-1")
        with self.assertRaises(je.EvaluationError):
            je.prepare_application(self.ev, PROFILE, ["skill-python", "skill-python"], "prep-1")

    def test_new_claim_injected_into_body(self):
        forged = copy.deepcopy(self.prep)
        forged["body"] += "\n- [skill] Rust expert"
        self.assertTrue(has(self.check(forged), "injected content"))
        # even with a consistent hash the rendering check still fails
        forged["content_sha256"] = je._prep_hash(forged["job_id"], forged["job_content_sha256"], forged["evaluation_sha256"],
                                                forged["profile_sha256"], forged["selected_claim_ids"], forged["body"])
        self.assertTrue(has(self.check(forged), "injected content"))

    def test_new_claim_injected_into_selection(self):
        forged = copy.deepcopy(self.prep)
        forged["selected_claim_ids"].append("skill-rust")
        forged["selected_claims"].append({"claim_id": "skill-rust", "kind": "skill", "text": "Rust", "employer": None,
                                          "start": None, "end": None, "evidence_ref": "ev-9"})
        self.assertTrue(has(self.check(forged), "not in the verified profile"))

    def test_altered_employer_or_dates_rejected(self):
        for field, value in (("employer", "Invented Corp"), ("start", "2015-01"), ("end", "2025-01"), ("text", "Led a team of 50")):
            forged = copy.deepcopy(self.prep)
            forged["selected_claims"][0][field] = value
            self.assertTrue(has(self.check(forged), "differ from the profile claims"), field)

    def test_approval_requires_human_and_binds_hash(self):
        for who in ("agent", "tool", "model"):
            with self.assertRaises(je.EvaluationError):
                je.approve_preparation(self.prep, self.ev, PROFILE, "synthetic-owner", who, "2026-01-02T00:00:00Z", {"synthetic-owner"})
        with self.assertRaises(je.EvaluationError):
            je.approve_preparation(self.prep, self.ev, PROFILE, "", "human", "2026-01-02T00:00:00Z", {""})
        approved = je.approve_preparation(self.prep, self.ev, PROFILE, "synthetic-owner", "human", "2026-01-02T00:00:00Z", {"synthetic-owner"})
        self.assertEqual(self.check(approved), [])
        self.assertEqual(approved["approval"]["content_sha256"], approved["content_sha256"])
        # reorder after approval: the approval no longer matches
        stale = copy.deepcopy(approved)
        stale["selected_claim_ids"].reverse()
        stale["selected_claims"].reverse()
        stale["body"] = je.render_body(stale["job_id"], [c for c in reversed([c for c in PROFILE["claims"] if c["claim_id"] in stale["selected_claim_ids"]])])
        errors = self.check(stale)
        self.assertTrue(errors)
        edited = je.edit_preparation(approved, self.ev, PROFILE, ["skill-python"])
        self.assertEqual((edited["state"], edited["approval"]), ("draft", None))

    def test_approved_without_or_with_wrong_approval(self):
        forged = copy.deepcopy(self.prep)
        forged["state"] = "approved"
        self.assertTrue(has(self.check(forged), "requires an approval"))
        forged["approval"] = {"approver": "synthetic-owner", "approver_type": "human", "approved_at": "2026-01-02T00:00:00Z", "content_sha256": "0" * 64,
                              "job_content_sha256": "0" * 64, "evaluation_sha256": "0" * 64, "profile_sha256": "0" * 64}
        self.assertTrue(has(self.check(forged), "not bound"))
        forged["approval"]["approver_type"] = "agent"
        self.assertTrue(has(self.check(forged), "must be by a human"))
        draft_with_approval = copy.deepcopy(self.prep)
        draft_with_approval["approval"] = {"approver": "x"}
        self.assertTrue(has(self.check(draft_with_approval), "only an approved"))

    def test_no_submission(self):
        with self.assertRaises(je.EvaluationError):
            je.mark_submitted(self.prep)
        forged = copy.deepcopy(self.prep)
        forged["submission_state"] = "submitted"
        self.assertTrue(has(self.check(forged), "not_submitted"))
        forged = copy.deepcopy(self.prep)
        forged["auto_submit"] = True
        self.assertTrue(has(self.check(forged), "auto_submit"))

    def test_nested_submitted_or_sent_states_in_bundle(self):
        for path, value in ((("preparation", "meta"), {"state": "submitted"}), (("evaluation", "note"), {"deep": [{"state": "sent"}]}),
                            (("profile", "submitted"), True)):
            doc = copy.deepcopy(build_bundle())
            doc[path[0]][path[1]] = copy.deepcopy(value)
            errors = je.validate_bundle(doc)
            self.assertTrue(has(errors, "draft-first") or has(errors, "unknown key"), path)
            self.assertTrue(has(errors, "draft-first"), path)

    def test_bundle_top_level_strictness(self):
        doc = build_bundle()
        doc["live_evidence"] = True
        doc["extra"] = 1
        errors = je.validate_bundle(doc)
        self.assertTrue(has(errors, "live_evidence") and has(errors, "unknown key 'extra'"))
        doc = build_bundle()
        doc["job"]["job_id"] = "job_" + "0" * 16
        self.assertTrue(has(je.validate_bundle(doc), "job reference"))

    def test_malformed_input_does_not_crash(self):
        for junk in (None, 1, [], "x", {"profile": 3}):
            self.assertTrue(je.validate_bundle(junk))
        self.assertTrue(je.validate_preparation(None, self.ev, PROFILE))
        self.assertTrue(je.validate_evaluation(self.ev, None))


class CrmStateTests(unittest.TestCase):
    def setUp(self):
        self.rec = crm.new_record("app-1", "job_" + "a" * 16, "Example Co", "Role", "2026-01-01T00:00:00Z", T)

    def test_tool_actor_cannot_set_applied(self):
        with self.assertRaises(crm.CrmError):
            crm.transition(self.rec, "applied_by_human", T, "2026-01-02T00:00:00Z", "auto")
        with self.assertRaises(crm.CrmError):
            crm.transition(self.rec, "applied_by_human", {"type": "human", "id": ""}, "2026-01-02T00:00:00Z", "x")
        with self.assertRaises(crm.CrmError):
            crm.transition(self.rec, "applied_by_human", None, "2026-01-02T00:00:00Z", "x")
        with self.assertRaises(crm.CrmError):
            crm.mark_submitted(self.rec)

    def test_forged_applied_state_without_human_actor_detected(self):
        for actor in (T, {"type": "agent", "id": "x"}, {"type": "human"}, {"type": "human", "id": "x", "extra": 1}):
            forged = copy.deepcopy(self.rec)
            forged["state"] = "applied_by_human"
            forged["history"].append({"seq": 2, "from": "prospect", "to": "applied_by_human", "at": "2026-01-02T00:00:00Z",
                                      "actor": actor, "source": "x"})
            self.assertTrue(crm.validate_application(forged), actor)
        forged = copy.deepcopy(self.rec)
        forged["state"] = "applied_by_human"  # state set without any history
        self.assertTrue(has(crm.validate_application(forged), "does not match the last history"))
        forged = copy.deepcopy(self.rec)
        forged["history"][0]["actor"] = H
        forged["history"][0]["to"] = "applied_by_human"
        self.assertTrue(crm.validate_application(forged))

    def test_illegal_and_unknown_transitions(self):
        for to in ("screening", "interview", "offer", "rejected", "submitted", "sent", "Applied_By_Human", "applied_by_humаn"):
            with self.assertRaises(crm.CrmError):
                crm.transition(self.rec, to, H, "2026-01-02T00:00:00Z", "x")
        done = crm.transition(self.rec, "withdrawn", H, "2026-01-02T00:00:00Z", "x")
        with self.assertRaises(crm.CrmError):
            crm.transition(done, "applied_by_human", H, "2026-01-03T00:00:00Z", "x")

    def test_timestamps_and_sequence(self):
        a = crm.transition(self.rec, "applied_by_human", H, "2026-01-02T00:00:00Z", "x")
        with self.assertRaises(crm.CrmError):
            crm.transition(a, "screening", H, "2026-01-01T12:00:00Z", "x")
        with self.assertRaises(crm.CrmError):
            crm.transition(a, "screening", H, "2026-01-05T00:00:00", "x")
        forged = copy.deepcopy(a)
        forged["history"][1]["seq"] = 7
        self.assertTrue(has(crm.validate_application(forged), "seq"))

    def test_unknown_fields_and_nested_states(self):
        for target, key in ((None, "total_applied"), ("history", "x"), ("actor", "x")):
            rec = copy.deepcopy(crm.transition(self.rec, "applied_by_human", H, "2026-01-02T00:00:00Z", "x"))
            if target is None:
                rec[key] = 5
            elif target == "history":
                rec["history"][1][key] = 5
            else:
                rec["history"][1]["actor"][key] = 5
            self.assertTrue(has(crm.validate_application(rec), "unknown key"), key)
        doc = build_crm_doc()
        doc["applications"][0]["history"][0]["source"] = "submitted"
        self.assertTrue(has(crm.validate_crm_document(doc), "draft-first"))
        doc = build_crm_doc()
        doc["applications"][0]["interviews"][0]["extra"] = {"state": "sent"}
        errors = crm.validate_crm_document(doc)
        self.assertTrue(has(errors, "draft-first") and has(errors, "unknown key"))
        doc = build_crm_doc()
        doc["applications"][1]["notes"] = {"nested": {"state": "submitted"}}
        self.assertTrue(has(crm.validate_crm_document(doc), "draft-first"))

    def test_id_case_and_lookalike(self):
        for bad in ("App-1", "APP-1", "арр-1", "app-1\n"):
            with self.assertRaises(crm.CrmError):
                crm.new_record(bad, "job_" + "a" * 16, "C", "R", "2026-01-01T00:00:00Z", T)
        with self.assertRaises(crm.CrmError):
            crm.new_record("app-1", "JOB_" + "a" * 16, "C", "R", "2026-01-01T00:00:00Z", T)
        apps = build_applications()
        apps[1]["application_id"] = "app-1"
        self.assertTrue(has(crm.validate_applications(apps), "duplicate id"))


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        self.apps = build_applications()

    def test_feedback_has_source_and_date(self):
        fb = self.apps[0]["interviews"][0]
        self.assertEqual(fb["source"], {"kind": "synthetic_fixture", "ref": "synthetic-note-1"})
        self.assertEqual(fb["date"], "2026-01-18")

    def test_feedback_validation(self):
        a = self.apps[0]
        bad_cases = [
            (dict(date="2026-02-30"), "date"), (dict(date="18/01/2026"), "date"), (dict(date="2026-01-18T00:00:00"), "date"),
            (dict(date="2025-12-01"), "before the application"), (dict(stage="offer"), "never reached"),
            (dict(stage="finished"), "stage"), (dict(source_kind="rumour"), "source.kind"), (dict(source_ref=""), "source.ref"),
            (dict(summary="  "), "summary"), (dict(feedback_id="FB-2"), "feedback_id"),
        ]
        for override, expected in bad_cases:
            args = dict(feedback_id="fb-2", date="2026-01-19", stage="interview", source_kind="candidate_notes",
                        source_ref="r", summary="s")
            args.update(override)
            with self.assertRaises(crm.CrmError, msg=str(override)) as ctx:
                crm.add_feedback(a, **args)
            self.assertIn(expected, str(ctx.exception))
        with self.assertRaises(crm.CrmError):
            crm.add_feedback(a, "FB-1", "2026-01-19", "interview", "candidate_notes", "r", "s")  # not a valid id
        with self.assertRaises(crm.CrmError):
            crm.add_feedback(a, "fb-1", "2026-01-19", "interview", "candidate_notes", "r", "s")  # duplicate

    def test_feedback_on_prospect_refused(self):
        with self.assertRaises(crm.CrmError):
            crm.add_feedback(self.apps[2], "fb-9", "2026-01-19", "interview", "candidate_notes", "r", "s")

    def test_feedback_missing_source_in_record(self):
        doc = build_crm_doc()
        del doc["applications"][0]["interviews"][0]["source"]
        self.assertTrue(has(crm.validate_crm_document(doc), "missing key 'source'"))


class AnalyticsTests(unittest.TestCase):
    def test_computed_from_raw_records(self):
        apps = build_applications()
        an = crm.compute_analytics(apps)
        self.assertEqual(an["application_count"], 3)
        self.assertEqual(an["current_state_counts"]["interview"], 1)
        self.assertEqual(an["current_state_counts"]["rejected"], 1)
        self.assertEqual(an["ever_reached_counts"]["applied_by_human"], 2)
        conv = {c["name"]: c for c in an["conversions"]}
        self.assertEqual((conv["prospect_to_applied"]["numerator"], conv["prospect_to_applied"]["denominator"]), (2, 3))
        self.assertEqual(conv["prospect_to_applied"]["rate"], 0.6667)
        self.assertEqual((conv["applied_to_screening"]["numerator"], conv["applied_to_screening"]["denominator"]), (1, 2))
        self.assertEqual(conv["applied_to_screening"]["rate"], 0.5)
        self.assertEqual(conv["interview_to_offer"]["rate"], 0.0)
        self.assertEqual(conv["interview_to_offer"]["status"], "ok")
        self.assertEqual(an["interview_feedback_count"], 1)

    def test_zero_denominator_is_not_applicable(self):
        an = crm.compute_analytics([])
        self.assertEqual(an["application_count"], 0)
        for c in an["conversions"]:
            self.assertEqual((c["denominator"], c["rate"], c["status"]), (0, None, "not_applicable"))
            self.assertEqual(c["reason"], "zero denominator")
        only_prospect = crm.compute_analytics(build_applications()[2:])
        conv = {c["name"]: c for c in only_prospect["conversions"]}
        self.assertEqual(conv["prospect_to_applied"]["rate"], 0.0)
        self.assertEqual(conv["applied_to_screening"]["status"], "not_applicable")
        self.assertIsNone(conv["applied_to_offer"]["rate"])

    def test_forged_summary_refused(self):
        apps = build_applications()
        good = crm.compute_analytics(apps)
        self.assertEqual(crm.verify_summary(apps, good), [])
        forged_variants = []
        f = copy.deepcopy(good); f["application_count"] = 30; forged_variants.append(f)
        f = copy.deepcopy(good); f["conversions"][1]["rate"] = 1.0; forged_variants.append(f)
        f = copy.deepcopy(good); f["conversions"][1]["numerator"] = 2; forged_variants.append(f)
        f = copy.deepcopy(good); f["conversions"][3].update(rate=0.9, status="ok"); forged_variants.append(f)
        f = copy.deepcopy(good); f["current_state_counts"]["offer"] = 1; forged_variants.append(f)
        f = copy.deepcopy(good); f["conversions"][1].update(rate=None, status="not_applicable", reason="zero denominator"); forged_variants.append(f)
        f = copy.deepcopy(good); f["extra_total"] = 1; forged_variants.append(f)
        for f in forged_variants:
            self.assertTrue(crm.verify_summary(apps, f))
            doc = {"schema_version": "1.0", "synthetic": True, "live_evidence": False, "applications": apps, "summary": f}
            self.assertTrue(has(crm.validate_crm_document(doc), "disagrees"))
        self.assertTrue(crm.verify_summary(apps, None))

    def test_summary_goes_stale_when_records_change(self):
        doc = build_crm_doc()
        doc["applications"].pop()
        self.assertTrue(has(crm.validate_crm_document(doc), "disagrees"))

    def test_stored_totals_in_records_rejected(self):
        apps = build_applications()
        apps[0]["applied_count"] = 99
        with self.assertRaises(crm.CrmError):
            crm.compute_analytics(apps)

    def test_invalid_records_do_not_produce_analytics(self):
        apps = build_applications()
        apps[1]["history"][1]["actor"] = T
        with self.assertRaises(crm.CrmError):
            crm.compute_analytics(apps)
        self.assertTrue(has(crm.verify_summary(apps, {}), "records invalid"))

    def test_malformed_input_does_not_crash(self):
        for junk in (None, 5, [], "x", {"applications": 3}, {"applications": [1, None]}):
            self.assertTrue(isinstance(crm.validate_crm_document(junk), list))
        self.assertTrue(crm.validate_crm_document({"applications": [{"history": [7]}]}))


ALLOW = {"synthetic-owner"}
TS = "2026-01-02T00:00:00Z"


class ReviewFixTests(unittest.TestCase):
    def setUp(self):
        self.ev = build_evaluation()
        self.prep = je.prepare_application(self.ev, PROFILE, ["skill-python"], "prep-1")
        self.approved = je.approve_preparation(self.prep, self.ev, PROFILE, "synthetic-owner", "human", TS, ALLOW)

    def check(self, prep, **kw):
        return je.validate_preparation(prep, self.ev, PROFILE, **kw)

    # 1: approval binds job content, evaluation and profile hashes
    def test_approval_binds_all_hashes(self):
        self.assertEqual(self.check(self.approved), [])
        for key in ("job_content_sha256", "evaluation_sha256", "profile_sha256"):
            self.assertEqual(self.approved["approval"][key], self.approved[key])
            forged = copy.deepcopy(self.approved)
            forged["approval"][key] = "0" * 64
            self.assertTrue(has(self.check(forged), "approval"), key)
        forged = copy.deepcopy(self.approved)
        forged["job_content_sha256"] = "1" * 64
        self.assertTrue(has(self.check(forged), "job_content_sha256"))
        # the content hash itself covers all three, so changing one without re-approval is detected
        a = je._prep_hash("job_" + "a" * 16, "1" * 64, "2" * 64, "3" * 64, ["x"], "b")
        self.assertNotEqual(a, je._prep_hash("job_" + "a" * 16, "9" * 64, "2" * 64, "3" * 64, ["x"], "b"))
        self.assertNotEqual(a, je._prep_hash("job_" + "a" * 16, "1" * 64, "9" * 64, "3" * 64, ["x"], "b"))
        self.assertNotEqual(a, je._prep_hash("job_" + "a" * 16, "1" * 64, "2" * 64, "9" * 64, ["x"], "b"))

    # 2 and 6: approver identity
    def test_approver_allowlist_and_reserved_ids(self):
        bad = [("crm-tool", {"crm-tool"}), ("agent", {"agent"}), ("claude", {"claude"}), ("Synthetic-Owner", {"Synthetic-Owner"}),
               ("", {""}), ("other-person", ALLOW), ("synthetic-owner", set()), ("synthetic-owner", None)]
        for who, allow in bad:
            with self.assertRaises(je.EvaluationError, msg=repr(who)):
                je.approve_preparation(self.prep, self.ev, PROFILE, who, "human", TS, allow)
        forged = copy.deepcopy(self.approved)
        forged["approval"]["approver"] = "crm-tool"
        self.assertTrue(has(self.check(forged), "approver"))
        forged["approval"]["approver"] = "Synthetic Owner"
        self.assertTrue(has(self.check(forged), "approver"))
        forged["approval"]["approver"] = "other-person"
        self.assertTrue(has(self.check(forged, allowed_approvers=ALLOW), "allowlist"))

    def test_crm_human_id_cannot_reuse_tool_or_reserved_id(self):
        rec = crm.new_record("app-1", "job_" + "a" * 16, "C", "R", "2026-01-01T00:00:00Z", T)
        for bad in ("crm-tool", "CRM-TOOL", "claude", "agent", "Not Valid"):
            with self.assertRaises(crm.CrmError, msg=bad):
                crm.transition(rec, "applied_by_human", {"type": "human", "id": bad}, TS, "x")
        forged = crm.transition(rec, "applied_by_human", H, TS, "x")
        forged["history"][1]["actor"]["id"] = "crm-tool"
        self.assertTrue(crm.validate_application(forged))

    # 3: malformed input raises the module error
    def test_builders_raise_module_error_on_malformed_input(self):
        ev, prof = self.ev, PROFILE
        calls = [
            (je.EvaluationError, lambda: je.evaluate_job([], prof, CRITERIA, "eval-1")),
            (je.EvaluationError, lambda: je.evaluate_job(job_record(), None, CRITERIA, "eval-1")),
            (je.EvaluationError, lambda: je.evaluate_job(job_record(), prof, None, "eval-1")),
            (je.EvaluationError, lambda: je.prepare_application(None, prof, ["skill-python"], "p")),
            (je.EvaluationError, lambda: je.prepare_application(ev, prof, None, "p")),
            (je.EvaluationError, lambda: je.approve_preparation(None, ev, prof, "synthetic-owner", "human", TS, ALLOW)),
            (je.EvaluationError, lambda: je.approve_preparation({"state": "draft"}, ev, prof, "synthetic-owner", "human", TS, ALLOW)),
            (je.EvaluationError, lambda: je.approve_preparation(self.prep, ev, prof, None, "human", TS, ALLOW)),
            (je.EvaluationError, lambda: je.approve_preparation(self.prep, ev, prof, "synthetic-owner", "human", None, ALLOW)),
            (je.EvaluationError, lambda: je.edit_preparation({}, ev, prof, ["skill-python"])),
            (je.EvaluationError, lambda: je.edit_preparation(None, ev, prof, ["skill-python"])),
            (crm.CrmError, lambda: crm.transition(None, "withdrawn", H, TS, "x")),
            (crm.CrmError, lambda: crm.transition({}, "withdrawn", H, TS, "x")),
            (crm.CrmError, lambda: crm.add_feedback({}, "fb-1", "2026-01-19", "interview", "candidate_notes", "r", "s")),
            (crm.CrmError, lambda: crm.add_feedback(None, "fb-1", "2026-01-19", "interview", "candidate_notes", "r", "s")),
            (crm.CrmError, lambda: crm.new_record("app-1", "job_" + "a" * 16, "C", "R", "2026-01-01T00:00:00Z", None)),
            (crm.CrmError, lambda: crm.new_record("app-1", "job_" + "a" * 16, "C", "R", None, T)),
            (crm.CrmError, lambda: crm.compute_analytics(None)),
            (crm.CrmError, lambda: crm.compute_analytics([None])),
        ]
        for n, (exc, call) in enumerate(calls):
            with self.assertRaises(exc, msg=f"call {n}"):
                call()

    # 4: feedback dates
    def test_feedback_date_after_now_refused(self):
        a = build_applications()[0]
        with self.assertRaises(crm.CrmError) as ctx:
            crm.add_feedback(a, "fb-2", "2026-03-01", "interview", "candidate_notes", "r", "s", now="2026-02-01T00:00:00Z")
        self.assertIn("future", str(ctx.exception))
        crm.add_feedback(a, "fb-2", "2026-02-01", "interview", "candidate_notes", "r", "s", now="2026-02-01T00:00:00Z")
        doc = copy.deepcopy(build_crm_doc())
        doc["applications"][0]["interviews"][0]["date"] = "2999-01-01"
        self.assertTrue(has(crm.validate_crm_document(doc), "future"))
        doc = copy.deepcopy(build_crm_doc())
        self.assertTrue(has(crm.validate_crm_document(doc, now="2026-01-10T00:00:00Z"), "future"))

    def test_feedback_after_terminal_state_refused(self):
        a = crm.transition(build_applications()[0], "rejected", H, "2026-01-20T00:00:00Z", "x")
        with self.assertRaises(crm.CrmError) as ctx:
            crm.add_feedback(a, "fb-2", "2026-01-25", "interview", "candidate_notes", "r", "s", now="2026-02-01T00:00:00Z")
        self.assertIn("terminal", str(ctx.exception))
        crm.add_feedback(a, "fb-2", "2026-01-20", "interview", "candidate_notes", "r", "s", now="2026-02-01T00:00:00Z")

    # 5: canonical comparison
    def test_summary_and_score_compare_canonically(self):
        apps = build_applications()
        good = crm.compute_analytics(apps)
        for path, value in ((("interview_feedback_count",), True), (("application_count",), 3.0),
                            (("ever_reached_counts", "interview"), 1.0), (("conversions", 0, "numerator"), 2.0)):
            forged = copy.deepcopy(good)
            node = forged
            for k in path[:-1]:
                node = node[k]
            node[path[-1]] = value
            self.assertTrue(crm.verify_summary(apps, forged), path)
        ev = copy.deepcopy(self.ev)
        ev["score"]["numerator"] = float(ev["score"]["numerator"])
        self.assertTrue(has(je.validate_evaluation(ev, PROFILE), "score does not match"))
        ev = copy.deepcopy(self.ev)
        ev["results"][0]["met"] = 1
        self.assertTrue(has(je.validate_evaluation(ev, PROFILE), "results do not match"))
        ev = copy.deepcopy(self.ev)
        ev["results"][0]["weight"] = float(ev["results"][0]["weight"])
        self.assertTrue(has(je.validate_evaluation(ev, PROFILE), "results do not match"))


class ReviewFix2Tests(unittest.TestCase):
    def setUp(self):
        self.ev = build_evaluation()
        self.prep = je.prepare_application(self.ev, PROFILE, ["skill-python"], "prep-1")

    def test_bundle_requires_allowlist_for_approved_state(self):
        doc = build_bundle()
        self.assertTrue(has(je.validate_bundle(doc), "allowlist"))
        self.assertTrue(has(je.validate_bundle(doc, allowed_approvers=set()), "allowlist"))
        self.assertTrue(has(je.validate_bundle(doc, allowed_approvers={"someone-else"}), "allowlist"))
        self.assertEqual(je.validate_bundle(doc, allowed_approvers=ALLOW), [])
        draft = build_bundle()
        draft["preparation"] = self.prep
        self.assertEqual(je.validate_bundle(draft), [])

    def test_seq_must_be_exact_int(self):
        a = crm.transition(build_applications()[2], "withdrawn", H, "2026-01-06T00:00:00Z", "x")
        for bad in (2.0, True, "2"):
            forged = copy.deepcopy(a)
            forged["history"][1]["seq"] = bad
            self.assertTrue(has(crm.validate_application(forged), "seq"), repr(bad))
        forged = copy.deepcopy(a)
        forged["history"][0]["seq"] = True
        self.assertTrue(has(crm.validate_application(forged), "seq"))

    def test_approved_at_not_future_and_not_before_job_import(self):
        def go(at, now=None):
            return je.approve_preparation(self.prep, self.ev, PROFILE, "synthetic-owner", "human", at, ALLOW, now=now)
        with self.assertRaises(je.EvaluationError):
            go("2999-01-01T00:00:00Z")
        with self.assertRaises(je.EvaluationError):
            go("2026-01-02T00:00:00Z", now="2026-01-01T12:00:00Z")
        with self.assertRaises(je.EvaluationError):
            go("2025-12-31T00:00:00Z")
        ok = go("2026-01-02T00:00:00Z", now="2026-01-02T00:00:00Z")
        self.assertEqual(je.validate_preparation(ok, self.ev, PROFILE), [])
        for at in ("2999-01-01T00:00:00Z", "2025-12-31T00:00:00Z"):
            forged = copy.deepcopy(ok)
            forged["approval"]["approved_at"] = at
            self.assertTrue(has(je.validate_preparation(forged, self.ev, PROFILE), "approved_at"), at)
        self.assertEqual(self.ev["job_captured_at"], "2026-01-01T00:00:00Z")

    def test_guard_converts_only_input_errors(self):
        g = je.guard(je.EvaluationError)
        for exc in (KeyError, TypeError, AttributeError, ValueError, IndexError):
            def f(exc=exc):
                raise exc("x")
            with self.assertRaises(je.EvaluationError):
                g(f)()
        for exc in (NameError, RuntimeError, ZeroDivisionError, AssertionError):
            def h(exc=exc):
                raise exc("x")
            with self.assertRaises(exc):
                g(h)()

    def test_tool_ids_anywhere_in_document_or_bundle(self):
        a = crm.new_record("app-1", "job_" + "a" * 16, "C", "R", "2026-01-01T00:00:00Z", {"type": "tool", "id": "ingest-job-7"})
        b = crm.new_record("app-2", "job_" + "b" * 16, "C", "R", "2026-01-01T00:00:00Z", T)
        b = crm.transition(b, "withdrawn", {"type": "human", "id": "ingest-job-7"}, TS, "x")
        self.assertEqual(crm.validate_application(b), [])  # fine alone
        doc = {"schema_version": "1.0", "synthetic": True, "live_evidence": False, "applications": [a, b]}
        self.assertTrue(has(crm.validate_crm_document(doc), "tool identity"))
        with self.assertRaises(crm.CrmError):
            crm.transition(a, "withdrawn", {"type": "human", "id": "ingest-job-7"}, TS, "x")
        with self.assertRaises(je.EvaluationError):
            je.approve_preparation(self.prep, self.ev, PROFILE, "ingest-job-7", "human", TS, {"ingest-job-7"},
                                   tool_ids={"ingest-job-7"})
        approved = je.approve_preparation(self.prep, self.ev, PROFILE, "synthetic-owner", "human", TS, ALLOW)
        self.assertTrue(has(je.validate_preparation(approved, self.ev, PROFILE, allowed_approvers=ALLOW, tool_ids={"synthetic-owner"}), "tool identity"))

    def test_single_canonicalizer(self):
        import hashlib
        obj = {"b": [1, 2.5], "a": "é"}
        self.assertEqual(je.canonical_hash(obj), hashlib.sha256(je.canon(obj).encode("utf-8")).hexdigest())
        with self.assertRaises(ValueError):
            je.canonical_hash({"x": float("nan")})
        self.assertFalse(je.same({"x": float("nan")}, {"x": float("nan")}))


if __name__ == "__main__":
    unittest.main()
