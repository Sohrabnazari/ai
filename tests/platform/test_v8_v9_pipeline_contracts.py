from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools import application_pipeline as ap  # noqa: E402
from tools import company_research as cr  # noqa: E402

try:
    import jsonschema
except ImportError:
    jsonschema = None

FIX = ROOT / "tests/platform/fixtures"
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
OWNER = "synthetic-owner"


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def has(errors, text):
    return any(text in e for e in errors)


class SchemaTests(unittest.TestCase):
    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_fixtures_match_schemas(self):
        for sname, fixtures in (
            ("company-research.schema.json", ["company-research", "company-observations", "fit-rubric", "fit-score"]),
            ("application-pipeline.schema.json", ["verified-profile", "cv-tailoring", "application", "story-bank", "interview-prep"]),
        ):
            sch = schema(sname)
            jsonschema.Draft202012Validator.check_schema(sch)
            for fx in fixtures:
                with self.subTest(fx):
                    jsonschema.validate(load(f"{fx}.synthetic.json"), sch)

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_schema_rejects_forbidden_shapes(self):
        sch = schema("application-pipeline.schema.json")
        app = load("application.synthetic.json")
        bad = copy.deepcopy(app)
        bad["state"] = "submitted_by_tool"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, sch)
        bad = copy.deepcopy(app)
        del bad["human_attestation"]
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, sch)
        tail = load("cv-tailoring.synthetic.json")
        tail["extra"] = 1
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(tail, sch)


class CompanyResearchTests(unittest.TestCase):
    def setUp(self):
        self.doc = load("company-research.synthetic.json")

    def test_fixture_valid(self):
        self.assertEqual(cr.validate_company_research(self.doc, NOW), [])

    def test_unsupported_field_refused(self):
        self.doc["facts"].append({"field": "revenue", "value": "10m", "evidence_refs": ["ev-note"]})
        self.assertTrue(has(cr.validate_company_research(self.doc), "unsupported"))

    def test_fact_without_evidence_refused(self):
        self.doc["facts"][2]["evidence_refs"] = []
        self.assertTrue(has(cr.validate_company_research(self.doc), "unsupported fact"))
        del self.doc["facts"][2]["evidence_refs"]
        self.assertTrue(cr.validate_company_research(self.doc))

    def test_dangling_and_lookalike_evidence_refs(self):
        for ref in ("ev-missing", "EV-NOTE", " ev-note", "ev-nоte"):
            with self.subTest(ref=ref):
                doc = copy.deepcopy(self.doc)
                doc["facts"][2]["evidence_refs"] = [ref]
                self.assertTrue(has(cr.validate_company_research(doc), "nonexistent evidence"))

    def test_noncanonical_ids_refused(self):
        for cid in ("Acme-Robotics", "acme-robotics ", "acme-rоbotics", "acme​robotics"):
            with self.subTest(cid=cid):
                doc = copy.deepcopy(self.doc)
                doc["company_id"] = cid
                self.assertTrue(has(cr.validate_company_research(doc), "company_id"))

    def test_evidence_shape_and_hash(self):
        self.doc["evidence"][0]["sha256"] = "ABC"
        self.assertTrue(has(cr.validate_company_research(self.doc), "sha256"))

    def test_stale_and_future_evidence(self):
        self.assertTrue(has(cr.validate_company_research(self.doc, NOW + timedelta(days=120)), "stale"))
        self.assertTrue(has(cr.validate_company_research(self.doc, NOW - timedelta(days=30)), "future"))

    def test_naive_now_refused(self):
        with self.assertRaises(cr.CompanyError):
            cr.validate_company_research(self.doc, datetime(2026, 12, 6))

    def test_unknown_fields_and_header(self):
        self.doc["extra"] = 1
        self.doc["facts"][0]["confidence"] = 0.9
        errors = cr.validate_company_research(self.doc)
        self.assertEqual(sum("unknown key" in e for e in errors), 2)
        doc = load("company-research.synthetic.json")
        doc["synthetic"] = False
        doc["live_evidence"] = True
        self.assertTrue(has(cr.validate_company_research(doc), "synthetic=true"))

    def test_nested_forbidden_states(self):
        for state in ("published", "sent", "submitted-by-tool"):
            with self.subTest(state=state):
                doc = copy.deepcopy(self.doc)
                doc["facts"][0]["status"] = state
                self.assertTrue(cr.validate_company_research(doc))

    def test_uncited_evidence_and_conflicts_refused(self):
        doc = copy.deepcopy(self.doc)
        doc["evidence"].append({**doc["evidence"][0], "evidence_id": "ev-extra"})
        self.assertTrue(has(cr.validate_company_research(doc), "not cited"))
        doc = copy.deepcopy(self.doc)
        doc["facts"].append({"field": "industry", "value": "retail", "evidence_refs": ["ev-note"]})
        self.assertTrue(has(cr.validate_company_research(doc), "conflicting"))

    def test_legal_name_required_and_invisible_chars(self):
        doc = copy.deepcopy(self.doc)
        del doc["facts"][0]
        self.assertTrue(has(cr.validate_company_research(doc), "legal_name"))
        doc = copy.deepcopy(self.doc)
        doc["facts"][2]["value"] = "indus​trial"
        self.assertTrue(has(cr.validate_company_research(doc), "invisible"))


class DedupTests(unittest.TestCase):
    def setUp(self):
        self.obs = load("company-observations.synthetic.json")

    def test_fixture_clusters(self):
        out = cr.deduplicate_companies(self.obs)
        sizes = sorted(len(c["members"]) for c in out["clusters"])
        self.assertEqual(sizes, [1, 1, 1, 2])
        merged = next(c for c in out["clusters"] if len(c["members"]) == 2)
        self.assertEqual(merged["members"], ["board-a/c-001", "board-b/c-777"])
        self.assertFalse(out["auto_merged_by_name_only"])

    def test_same_name_different_domain_is_ambiguous_not_merged(self):
        out = cr.deduplicate_companies(self.obs)
        kinds = {a["kind"] for a in out["ambiguities"]}
        self.assertIn("same_name_different_domain", kinds)
        self.assertIn("name_only_match", kinds)
        for c in out["clusters"]:
            self.assertFalse({"board-c/c-310"} < set(c["members"]) and len(c["members"]) > 1)

    def test_name_only_never_merges(self):
        obs = self.obs
        obs["observations"] = [o for o in obs["observations"] if o["ref"] in ("c-002", "c-778")]
        out = cr.deduplicate_companies(obs)
        self.assertEqual(len(out["clusters"]), 2)
        self.assertEqual(out["ambiguities"][0]["kind"], "name_only_match")

    def test_same_domain_different_name_ambiguous(self):
        self.obs["observations"] = [
            {"source_id": "board-a", "ref": "x-1", "name": "Globex", "domain": "globex.example"},
            {"source_id": "board-b", "ref": "x-2", "name": "Initech", "domain": "globex.example"}]
        out = cr.deduplicate_companies(self.obs)
        self.assertEqual(len(out["clusters"]), 2)
        self.assertEqual(out["ambiguities"][0]["kind"], "same_domain_different_name")

    def test_case_whitespace_punctuation_normalised_for_comparison_only(self):
        self.assertEqual(cr.normalize_company_name("  ACME   Robotics, Inc. "), "acme robotics")
        self.assertEqual(cr.normalize_company_name("Acme Robotics Corporation Ltd"), "acme robotics")
        self.assertNotEqual(cr.normalize_company_name("Acme Robotics Holdings"), cr.normalize_company_name("Acme Robotics"))

    def test_unicode_lookalike_company_never_merged(self):
        self.obs["observations"] = [
            {"source_id": "board-a", "ref": "x-1", "name": "Acme Robotics", "domain": "acme-robotics.example"},
            {"source_id": "board-b", "ref": "x-2", "name": "Acme Rоbotics", "domain": "acme-robotics.example"}]
        out = cr.deduplicate_companies(self.obs)
        self.assertEqual(len(out["clusters"]), 2)
        self.assertEqual(out["ambiguities"][0]["kind"], "lookalike_name")
        self.assertTrue(any(c["identity_suspect"] for c in out["clusters"]))

    def test_fullwidth_and_compat_forms_normalise_but_need_domain(self):
        self.obs["observations"] = [
            {"source_id": "board-a", "ref": "x-1", "name": "ACME ROBOTICS"},
            {"source_id": "board-b", "ref": "x-2", "name": "Acme Robotics"}]
        out = cr.deduplicate_companies(self.obs)
        self.assertEqual(len(out["clusters"]), 2)

    def test_invisible_chars_and_noncanonical_ids_refused(self):
        for name in ("Acme​ Robotics", "Acme‮Robotics"):
            with self.subTest(name=name):
                obs = copy.deepcopy(self.obs)
                obs["observations"][0]["name"] = name
                with self.assertRaises(cr.CompanyError):
                    cr.deduplicate_companies(obs)
        for ref in ("C-001", " c-001", "c-0о1"):
            with self.subTest(ref=ref):
                obs = copy.deepcopy(self.obs)
                obs["observations"][0]["ref"] = ref
                with self.assertRaises(cr.CompanyError):
                    cr.deduplicate_companies(obs)

    def test_domain_must_be_canonical(self):
        for domain in ("Acme.example", "https://acme.example", "www.acme.example", "acme.example/x", "acme.exаmple"):
            with self.subTest(domain=domain):
                obs = copy.deepcopy(self.obs)
                obs["observations"][0]["domain"] = domain
                self.assertTrue(cr.validate_observations(obs))

    def test_duplicate_observation_refused(self):
        self.obs["observations"].append(dict(self.obs["observations"][0]))
        self.assertTrue(has(cr.validate_observations(self.obs), "duplicate"))

    def test_order_independent_and_unknown_fields(self):
        a = cr.deduplicate_companies(self.obs)
        self.obs["observations"].reverse()
        self.assertEqual(a, cr.deduplicate_companies(self.obs))
        self.obs["observations"][0]["website"] = "x"
        self.assertTrue(has(cr.validate_observations(self.obs), "unknown key"))


class FitScoreTests(unittest.TestCase):
    def setUp(self):
        self.rubric = load("fit-rubric.synthetic.json")
        self.fit = load("fit-score.synthetic.json")

    def test_fixture_valid_and_total(self):
        self.assertEqual(cr.validate_fit_score(self.fit, self.rubric, NOW), [])
        self.assertEqual(self.fit["total"], 58.0)

    def test_extra_criterion_cannot_inflate(self):
        self.fit["criteria"].append({"criterion_id": "culture-bonus", "weight": 50, "score": 100,
                                     "rationale": "unlisted", "evidence_refs": ["ev-job"]})
        self.fit["total"] = 108.0
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "not in the rubric"))

    def test_build_refuses_extra_assessment(self):
        with self.assertRaises(cr.CompanyError):
            cr.build_fit_score(self.rubric, {
                "core-skills": {"score": 80, "rationale": "r", "evidence_refs": ["ev-job"]},
                "seniority": {"score": 60, "rationale": "r", "evidence_refs": ["ev-job"]},
                "location": {"score": 0, "rationale": "r"},
                "bonus": {"score": 100, "rationale": "r", "evidence_refs": ["ev-job"]}},
                self.fit["evidence"], "fit-9", "job-acme-001", "acme-robotics")

    def test_reweighting_and_dropping_refused(self):
        self.fit["criteria"][0]["weight"] = 90
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "rubric weight"))
        fit = load("fit-score.synthetic.json")
        del fit["criteria"][2]
        self.assertTrue(has(cr.validate_fit_score(fit, self.rubric), "missing"))

    def test_lookalike_criterion_id_refused(self):
        self.fit["criteria"][1]["criterion_id"] = "sеniority"
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "not in the rubric"))
        self.fit["criteria"][1]["criterion_id"] = "Seniority"
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "not in the rubric"))

    def test_total_must_match(self):
        self.fit["total"] = 99.0
        self.fit["approval"]["content_hash"] = cr.fit_content_hash(self.fit)
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "total must equal"))

    def test_positive_score_needs_evidence_and_valid_refs(self):
        self.fit["criteria"][0]["evidence_refs"] = []
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "needs evidence_refs"))
        fit = load("fit-score.synthetic.json")
        fit["criteria"][0]["evidence_refs"] = ["ev-nope"]
        self.assertTrue(has(cr.validate_fit_score(fit, self.rubric), "nonexistent"))

    def test_score_bounds_and_types(self):
        for bad in (101, -1, 55.5, True, "80"):
            with self.subTest(bad=bad):
                fit = load("fit-score.synthetic.json")
                fit["criteria"][0]["score"] = bad
                self.assertTrue(cr.validate_fit_score(fit, self.rubric))

    def test_rubric_hash_binding_and_weights(self):
        self.rubric["criteria"][0]["weight"] = 60
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "sum to 100"))
        rubric = load("fit-rubric.synthetic.json")
        rubric["criteria"][0]["description"] = "reworded after scoring"
        self.assertTrue(has(cr.validate_fit_score(self.fit, rubric), "rubric_sha256"))

    def test_decision_authority_and_stale_evidence(self):
        self.fit["decision_authority"] = "tool"
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "decision_authority"))
        fit = load("fit-score.synthetic.json")
        self.assertTrue(has(cr.validate_fit_score(fit, self.rubric, NOW + timedelta(days=200)), "stale"))

    def test_unknown_field_and_nested_state(self):
        self.fit["criteria"][0]["bonus"] = 5
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric), "unknown key"))
        fit = load("fit-score.synthetic.json")
        fit["criteria"][0]["rationale_status"] = "sent"
        self.assertTrue(cr.validate_fit_score(fit, self.rubric))


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.profile = load("verified-profile.synthetic.json")
        self.tailoring = load("cv-tailoring.synthetic.json")
        self.app = load("application.synthetic.json")
        self.t0 = datetime(2026, 12, 2, 9, 0, tzinfo=timezone.utc)

    def ready_app(self):
        app = ap.new_application("app-x-001", OWNER, "job-acme-001", "acme-robotics", self.profile, self.t0)
        approval = ap.approve_tailoring(self.tailoring, self.profile, "synthetic-reviewer", self.t0, "app-x-001")
        return ap.transition(app, "ready", "human", OWNER, self.t0, profile=self.profile, tailoring=self.tailoring,
                             approval=approval)

    def test_fixture_valid(self):
        self.assertEqual(ap.validate_application(self.app, NOW), [])
        self.assertEqual(self.app["state"], "submitted_by_human")

    def test_full_lifecycle(self):
        app = self.ready_app()
        att = {"attested_by": OWNER, "application_id": "app-x-001", "attested_at": self.t0.isoformat(), "channel": "manual_email"}
        app = ap.transition(app, "submitted_by_human", "human", OWNER, self.t0 + timedelta(hours=1), attestation=att)
        app = ap.transition(app, "interview", "human", OWNER, self.t0 + timedelta(days=3))
        app = ap.transition(app, "closed", "human", OWNER, self.t0 + timedelta(days=9), closed_reason="offer_declined")
        self.assertEqual(ap.validate_application(app, NOW + timedelta(days=30)), [])
        self.assertEqual([h["state"] for h in app["state_history"]], list(ap.STATES))

    def test_tool_cannot_set_submitted_state(self):
        app = self.ready_app()
        att = {"attested_by": OWNER, "application_id": "app-x-001", "attested_at": self.t0.isoformat(), "channel": "manual_email"}
        with self.assertRaises(ap.ApplicationError):
            ap.transition(app, "submitted_by_human", "tool", "pipeline-tool", self.t0, attestation=att)
        for state in ("interview", "ready"):
            with self.assertRaises(ap.ApplicationError):
                ap.transition(self.ready_app() if state == "interview" else
                              ap.new_application("app-y-001", OWNER, "job-acme-001", "acme-robotics", self.profile, self.t0),
                              state, "tool", "pipeline-tool", self.t0)

    def test_hand_edited_tool_submission_rejected(self):
        app = copy.deepcopy(self.app)
        app["state_history"][-1]["actor_type"] = "tool"
        self.assertTrue(has(ap.validate_application(app), "cannot be set by a tool"))
        app = copy.deepcopy(self.app)
        app["state_history"][-1]["actor"] = "someone-else"
        self.assertTrue(has(ap.validate_application(app), "application owner"))

    def test_submission_requires_attestation(self):
        app = copy.deepcopy(self.app)
        del app["human_attestation"]
        self.assertTrue(has(ap.validate_application(app), "human_attestation is required"))
        app = copy.deepcopy(self.app)
        app["human_attestation"]["attested_by"] = "pipeline-tool"
        self.assertTrue(has(ap.validate_application(app), "application owner"))
        with self.assertRaises(ap.ApplicationError):
            ap.transition(self.ready_app(), "submitted_by_human", "human", OWNER, self.t0 + timedelta(hours=1))

    def test_nested_forbidden_states(self):
        for value in ("submitted_by_tool", "submitted", "sent", "published", "Submitted-By-Tool", "submitted-by-human"):
            with self.subTest(value=value):
                app = copy.deepcopy(self.app)
                app["state"] = value
                self.assertTrue(ap.validate_application(app))
                app = copy.deepcopy(self.app)
                app["state_history"][0]["state"] = value
                self.assertTrue(ap.validate_application(app))
        for key in ("submitted_by_tool", "sent_at", "published"):
            with self.subTest(key=key):
                app = copy.deepcopy(self.app)
                app["state_history"][1][key] = "x"
                errors = ap.validate_application(app)
                self.assertTrue(has(errors, "key names") or has(errors, "unknown key"))
        app = copy.deepcopy(self.app)
        app["human_attestation"]["note"] = {"status": {"value": "sent"}}
        self.assertTrue(has(ap.validate_application(app), "names a publication"))

    def test_skipping_and_backwards_rejected(self):
        app = copy.deepcopy(self.app)
        del app["state_history"][1]
        self.assertTrue(has(ap.validate_application(app), "not allowed"))
        app = copy.deepcopy(self.app)
        app["state_history"].append({"state": "ready", "at": "2026-12-04T09:00:00Z", "actor_type": "human", "actor": OWNER})
        app["state"] = "ready"
        self.assertTrue(has(ap.validate_application(app), "not allowed"))
        with self.assertRaises(ap.ApplicationError):
            ap.transition(ap.new_application("app-z-001", OWNER, "job-acme-001", "acme-robotics", self.profile, self.t0),
                          "interview", "human", OWNER, self.t0)

    def test_state_must_match_history_and_unknown_fields(self):
        app = copy.deepcopy(self.app)
        app["state"] = "interview"
        self.assertTrue(has(ap.validate_application(app), "last state_history"))
        app = copy.deepcopy(self.app)
        app["submit_url"] = "https://x.example"
        self.assertTrue(has(ap.validate_application(app), "unknown key"))
        app = copy.deepcopy(self.app)
        app["state_history"][0]["extra"] = 1
        self.assertTrue(has(ap.validate_application(app), "unknown key"))

    def test_timestamps(self):
        app = copy.deepcopy(self.app)
        app["state_history"][2]["at"] = "2026-12-01T00:00:00Z"
        self.assertTrue(has(ap.validate_application(app), "backwards"))
        app = copy.deepcopy(self.app)
        app["state_history"][2]["at"] = "2026-12-03T09:00:00"
        self.assertTrue(has(ap.validate_application(app), "strict"))
        self.assertTrue(has(ap.validate_application(self.app, self.t0), "future"))

    def test_closed_needs_reason_and_ids_canonical(self):
        app = copy.deepcopy(self.app)
        app["state_history"].append({"state": "closed", "at": "2026-12-05T09:00:00Z", "actor_type": "human", "actor": OWNER})
        app["state"] = "closed"
        self.assertTrue(has(ap.validate_application(app), "closed_reason"))
        app = copy.deepcopy(self.app)
        app["owner"] = "Synthetic-Owner"
        self.assertTrue(has(ap.validate_application(app), "owner"))
        app = copy.deepcopy(self.app)
        app["application_id"] = "app-acme-0о1"
        self.assertTrue(has(ap.validate_application(app), "application_id"))

    def test_ready_requires_approval_bound_to_content(self):
        app = ap.new_application("app-q-001", OWNER, "job-acme-001", "acme-robotics", self.profile, self.t0)
        with self.assertRaises(ap.ApplicationError):
            ap.transition(app, "ready", "human", OWNER, self.t0)
        stale = ap.approve_tailoring(self.tailoring, self.profile, "synthetic-reviewer", self.t0, "app-x-001")
        edited = copy.deepcopy(self.tailoring)
        edited["skills"] = ["python"]
        with self.assertRaises(ap.ApplicationError):
            ap.transition(app, "ready", "human", OWNER, self.t0, profile=self.profile, tailoring=edited, approval=stale)
        ready = self.ready_app()
        self.assertEqual(ap.check_ready_binding(ready, self.tailoring, self.profile), [])
        self.assertTrue(has(ap.check_ready_binding(ready, edited, self.profile), "edited after approval"))

    def test_approval_must_be_human_typed(self):
        ready = self.ready_app()
        ready["ready_approval"]["approver_type"] = "tool"
        self.assertTrue(has(ap.validate_application(ready), "human reviewer"))


class TailoringTests(unittest.TestCase):
    def setUp(self):
        self.profile = load("verified-profile.synthetic.json")
        self.t = load("cv-tailoring.synthetic.json")

    def errors(self):
        return ap.validate_cv_tailoring(self.t, self.profile)

    def test_fixture_valid_reorder_and_reword(self):
        self.assertEqual(self.errors(), [])
        self.t["skills"].reverse()
        self.t["roles"].append({"role_id": "role-backend", "bullets": [
            {"bullet_id": "b-api", "op": "keep", "text": "Built internal APIs in Python used by 5 teams"}]})
        self.t["roles"].reverse()
        self.assertEqual(self.errors(), [])

    def test_new_skill_rejected(self):
        for sid in ("rust", "Python", "pythоn", "python "):
            with self.subTest(sid=sid):
                t = copy.deepcopy(self.t)
                t["skills"].append(sid)
                self.assertTrue(has(ap.validate_cv_tailoring(t, self.profile), "not in the verified profile"))

    def test_new_claim_in_reword_rejected(self):
        for text in (
            "Reduced deployment time from 40 minutes to 8 minutes across 12 services using Kubernetes and Terraform",
            "Reduced deployment time from 40 minutes to 4 minutes across 12 services",
            "Reduced deployment time from 40 minutes to 8 minutes across 120 services",
            "Eliminated deployment time from 40 minutes to 8 minutes across 12 services",
            "Reduced deployment time from 40 minutes to 8 minutes across 12 services, not 11",
            "Reduced deployment time across services",
        ):
            with self.subTest(text=text):
                t = copy.deepcopy(self.t)
                t["roles"][0]["bullets"][0]["text"] = text
                self.assertTrue(has(ap.validate_cv_tailoring(t, self.profile), "new claim rejected")
                                or has(ap.validate_cv_tailoring(t, self.profile), "figure"))

    def test_lookalike_and_invisible_rewording_rejected(self):
        for text in ("Reduced deployment time from 40 minutes to 8 minutes across 12 sеrvices",
                     "Reduced deployment time from 40 minutes to 8 minutes across 12 services​"):
            with self.subTest(text=text):
                t = copy.deepcopy(self.t)
                t["roles"][0]["bullets"][0]["text"] = text
                self.assertTrue(self.errors_for(t))

    def errors_for(self, t):
        return ap.validate_cv_tailoring(t, self.profile)

    def test_new_or_changed_dates_titles_rejected(self):
        for key, value in (("start", "2019-03"), ("end", "2025-01"), ("title", "Principal Engineer"), ("employer", "Other Corp")):
            with self.subTest(key=key):
                t = copy.deepcopy(self.t)
                t["roles"][0][key] = value
                self.assertTrue(has(self.errors_for(t), "differs from the verified profile"))

    def test_keep_must_be_exact_and_unknown_ids_rejected(self):
        t = copy.deepcopy(self.t)
        t["roles"][0]["bullets"][1]["text"] = "Mentored 4 junior engineers on incident response"
        self.assertTrue(has(self.errors_for(t), "exact source text"))
        t = copy.deepcopy(self.t)
        t["roles"][0]["bullets"][0]["bullet_id"] = "b-new"
        self.assertTrue(has(self.errors_for(t), "not a bullet of this role"))
        t = copy.deepcopy(self.t)
        t["roles"][0]["bullets"][0]["bullet_id"] = "b-api"
        self.assertTrue(has(self.errors_for(t), "not a bullet of this role"))
        t = copy.deepcopy(self.t)
        t["roles"][0]["role_id"] = "role-ceo"
        self.assertTrue(has(self.errors_for(t), "not in the verified profile"))

    def test_unknown_fields_op_and_duplicates(self):
        t = copy.deepcopy(self.t)
        t["summary"] = "Visionary leader"
        self.assertTrue(has(self.errors_for(t), "unknown key"))
        t = copy.deepcopy(self.t)
        t["roles"][0]["bullets"][0]["op"] = "add"
        self.assertTrue(has(self.errors_for(t), "keep or reword"))
        t = copy.deepcopy(self.t)
        t["roles"][0]["bullets"].append(copy.deepcopy(t["roles"][0]["bullets"][0]))
        self.assertTrue(has(self.errors_for(t), "twice"))

    def test_profile_hash_binding(self):
        profile = copy.deepcopy(self.profile)
        profile["roles"][0]["bullets"][0]["text"] += " and more"
        self.assertTrue(has(ap.validate_cv_tailoring(self.t, profile), "profile_sha256"))

    def test_profile_itself_must_be_valid_and_forbidden_states(self):
        profile = copy.deepcopy(self.profile)
        profile["roles"][0]["start"] = "March 2021"
        self.assertTrue(has(ap.validate_cv_tailoring(self.t, profile), "profile invalid"))
        profile = copy.deepcopy(self.profile)
        profile["roles"][0]["published"] = True
        self.assertTrue(ap.validate_profile(profile))


class InterviewPrepTests(unittest.TestCase):
    def setUp(self):
        self.bank = load("story-bank.synthetic.json")
        self.prep = load("interview-prep.synthetic.json")

    def errors(self):
        return ap.validate_interview_prep(self.prep, self.bank)

    def test_fixture_valid(self):
        self.assertEqual(self.errors(), [])

    def test_item_without_story_refused(self):
        self.prep["items"][0]["story_refs"] = []
        self.assertTrue(has(self.errors(), "must cite story bank"))
        del self.prep["items"][0]["story_refs"]
        self.assertTrue(self.errors())

    def test_unknown_or_lookalike_story_ref_refused(self):
        for ref in ("story-none", "Story-Deploy", "story-dеploy", "story-deploy "):
            with self.subTest(ref=ref):
                prep = copy.deepcopy(self.prep)
                prep["items"][0]["story_refs"] = [ref]
                prep["items"][0]["talking_points"][0]["story_ref"] = ref
                self.assertTrue(self.errors_for(prep))

    def errors_for(self, prep):
        return ap.validate_interview_prep(prep, self.bank)

    def test_talking_point_must_cite_item_story(self):
        self.prep["items"][0]["talking_points"][0]["story_ref"] = "story-mentor"
        self.assertTrue(has(self.errors(), "item's cited stories"))

    def test_invented_figure_refused(self):
        self.prep["items"][0]["talking_points"][0]["text"] = "Deployment time fell from 40 minutes to 2 minutes"
        self.assertTrue(has(self.errors(), "figure '2'"))

    def test_unapproved_story_cannot_back_prep(self):
        story = self.bank["stories"][0]
        story["state"] = "draft"
        story["approval"] = None
        self.assertTrue(has(self.errors(), "only approved stories"))

    def test_tampered_story_body_detected(self):
        self.bank["stories"][0]["body"] += "\nResult: 99% faster"
        self.assertTrue(has(self.errors(), "story bank invalid"))

    def test_wrong_kind_and_publication_record_in_bank(self):
        self.bank["stories"][0]["kind"] = "post"
        self.assertTrue(has(self.errors(), "story_bank_entry"))
        bank = load("story-bank.synthetic.json")
        bank["stories"][0]["publication"] = {"published_by": "x", "manual": True}
        self.assertTrue(ap.validate_story_bank(bank))

    def test_unknown_fields_and_nested_state(self):
        self.prep["items"][0]["confidence"] = 1
        self.assertTrue(has(self.errors(), "unknown key"))
        prep = load("interview-prep.synthetic.json")
        prep["items"][0]["talking_points"][0]["status"] = "sent"
        self.assertTrue(self.errors_for(prep))


class SafetyTests(unittest.TestCase):
    def test_modules_have_no_network_imports(self):
        for name in ("company_research.py", "application_pipeline.py"):
            text = (ROOT / "tools" / name).read_text(encoding="utf-8")
            for banned in ("urllib.request", "import requests", "import socket", "http.client", "subprocess"):
                self.assertNotIn(banned, text, f"{name} imports {banned}")

    def test_cli_runs_on_fixtures(self):
        self.assertEqual(cr.main([str(FIX / "company-research.synthetic.json"), "--now", "2026-12-06T12:00:00Z"]), 0)
        self.assertEqual(ap.main([str(FIX / "application.synthetic.json"), "--now", "2026-12-06T12:00:00Z",
                                  "--tailoring", str(FIX / "cv-tailoring.synthetic.json"),
                                  "--profile", str(FIX / "verified-profile.synthetic.json")]), 0)
        self.assertEqual(ap.main([str(FIX / "cv-tailoring.synthetic.json"), "--profile",
                                  str(FIX / "verified-profile.synthetic.json")]), 0)
        self.assertEqual(ap.main([str(FIX / "interview-prep.synthetic.json"), "--story-bank",
                                  str(FIX / "story-bank.synthetic.json")]), 0)
        self.assertEqual(cr.main([str(FIX / "fit-score.synthetic.json"), "--rubric", str(FIX / "fit-rubric.synthetic.json"),
                                  "--research", str(FIX / "company-research.synthetic.json"), "--now", "2026-12-06T12:00:00Z"]), 0)


if __name__ == "__main__":
    unittest.main()
