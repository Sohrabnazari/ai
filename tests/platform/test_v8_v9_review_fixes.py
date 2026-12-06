"""Review-fix regression tests for V8/V9 offline contracts (binding, reserved ids, robustness)."""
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

FIX = ROOT / "tests/platform/fixtures"
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
T0 = datetime(2026, 12, 2, 9, 0, tzinfo=timezone.utc)
OWNER, REVIEWER = "synthetic-owner", "synthetic-reviewer"


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def has(errors, text):
    return any(text in e for e in errors)


class Base(unittest.TestCase):
    def setUp(self):
        self.profile = load("verified-profile.synthetic.json")
        self.tailoring = load("cv-tailoring.synthetic.json")
        self.app = load("application.synthetic.json")
        self.rubric = load("fit-rubric.synthetic.json")
        self.fit = load("fit-score.synthetic.json")
        self.research = load("company-research.synthetic.json")

    def draft(self, job_ref="job-acme-001"):
        return ap.new_application("app-x-001", OWNER, job_ref, "acme-robotics", self.profile, T0)

    def ready(self, tailoring=None, reviewer=REVIEWER, at=None):
        tailoring = tailoring or self.tailoring
        approval = ap.approve_tailoring(tailoring, self.profile, reviewer, at or T0, "app-x-001")
        return ap.transition(self.draft(), "ready", "human", OWNER, at or T0, profile=self.profile,
                             tailoring=tailoring, approval=approval)


class Item1Binding(Base):
    def test_job_ref_mismatch_refused(self):
        t = copy.deepcopy(self.tailoring)
        t["job_ref"] = "job-other-999"
        with self.assertRaises(ap.ApplicationError):
            self.ready(t)

    def test_profile_hash_mismatch_refused(self):
        t = copy.deepcopy(self.tailoring)
        t["profile_sha256"] = "0" * 64
        with self.assertRaises(ap.ApplicationError):
            self.ready(t)

    def test_approval_in_future_refused(self):
        approval = ap.approve_tailoring(self.tailoring, self.profile, REVIEWER, T0 + timedelta(days=5), "app-x-001")
        with self.assertRaises(ap.ApplicationError):
            ap.transition(self.draft(), "ready", "human", OWNER, T0, profile=self.profile,
                          tailoring=self.tailoring, approval=approval)

    def test_approval_before_tailoring_refused(self):
        with self.assertRaises(ap.ApplicationError):
            self.ready(at=datetime(2026, 11, 1, tzinfo=timezone.utc))

    def test_validate_application_rechecks_hash(self):
        app = self.ready()
        self.assertEqual(ap.validate_application(app, NOW, self.tailoring, self.profile), [])
        edited = copy.deepcopy(self.tailoring)
        edited["skills"] = ["python"]
        self.assertTrue(has(ap.validate_application(app, NOW, edited, self.profile), "edited after approval"))
        other = copy.deepcopy(self.tailoring)
        other["job_ref"] = "job-other-999"
        self.assertTrue(has(ap.validate_application(app, NOW, other, self.profile), "job_ref"))

    def test_cli_requires_binding_inputs(self):
        path = str(FIX / "application.synthetic.json")
        self.assertEqual(ap.main([path, "--now", "2026-12-06T12:00:00Z"]), 1)
        args = [path, "--now", "2026-12-06T12:00:00Z", "--tailoring", str(FIX / "cv-tailoring.synthetic.json"),
                "--profile", str(FIX / "verified-profile.synthetic.json")]
        self.assertEqual(ap.main(args), 0)


class Item2Attestation(Base):
    def test_attestation_must_carry_application_id(self):
        app = copy.deepcopy(self.app)
        app["human_attestation"]["application_id"] = "app-other-001"
        self.assertTrue(has(ap.validate_application(app), "application_id"))
        del app["human_attestation"]["application_id"]
        self.assertTrue(ap.validate_application(app))

    def test_attestation_before_ready_approval_refused(self):
        app = copy.deepcopy(self.app)
        app["human_attestation"]["attested_at"] = "2026-12-01T00:00:00Z"
        self.assertTrue(has(ap.validate_application(app), "window"))

    def test_attestation_after_submission_refused(self):
        app = copy.deepcopy(self.app)
        app["human_attestation"]["attested_at"] = "2026-12-05T00:00:00Z"
        self.assertTrue(has(ap.validate_application(app), "window"))

    def test_transition_refuses_foreign_attestation(self):
        app = self.ready()
        att = {"attested_by": OWNER, "application_id": "app-other-001", "attested_at": T0.isoformat(),
               "channel": "manual_email"}
        with self.assertRaises(ap.ApplicationError):
            ap.transition(app, "submitted_by_human", "human", OWNER, T0 + timedelta(hours=1), attestation=att)


class Item3Reserved(Base):
    def test_reserved_ids_refused_as_human(self):
        for rid in ("pipeline-tool", "new_application", "pipeline.tool", "bots"):
            with self.subTest(rid=rid):
                app = copy.deepcopy(self.app)
                app["state_history"][1]["actor"] = rid
                self.assertTrue(has(ap.validate_application(app), "reserved"))
                app = copy.deepcopy(self.app)
                app["ready_approval"]["reviewer"] = rid
                self.assertTrue(ap.validate_application(app))

    def test_transition_refuses_reserved_human_actor(self):
        with self.assertRaises(ap.ApplicationError):
            ap.transition(self.draft(), "ready", "human", "pipeline-tool", T0, profile=self.profile,
                          tailoring=self.tailoring,
                          approval=ap.approve_tailoring(self.tailoring, self.profile, REVIEWER, T0, "app-x-001"))
        with self.assertRaises(ap.ApplicationError):
            ap.approve_tailoring(self.tailoring, self.profile, "pipeline-tool", T0, "app-x-001")

    def test_reviewer_must_differ_from_owner(self):
        with self.assertRaises(ap.ApplicationError):
            self.ready(reviewer=OWNER)
        app = copy.deepcopy(self.app)
        app["ready_approval"]["reviewer"] = OWNER
        self.assertTrue(has(ap.validate_application(app), "owner"))

    def test_story_approver_reserved(self):
        bank = load("story-bank.synthetic.json")
        bank["stories"][0]["approval"]["approver"] = "pipeline-tool"
        self.assertTrue(has(ap.validate_story_bank(bank), "reserved"))


class Item4FitDecider(Base):
    def test_fixture_has_decider_and_rubric_owner(self):
        self.assertEqual(cr.validate_fit_score(self.fit, self.rubric, NOW), [])
        self.assertIn("owner", self.rubric)
        self.assertIn("decider", self.fit)

    def test_missing_or_reserved_decider_refused(self):
        for mutate in (lambda f: f.pop("decider"), lambda f: f.update(decider="pipeline-tool"),
                       lambda f: f.pop("approval"), lambda f: f["approval"].update(approved_by="someone-else"),
                       lambda f: f["approval"].update(content_hash="0" * 64)):
            fit = copy.deepcopy(self.fit)
            mutate(fit)
            self.assertTrue(cr.validate_fit_score(fit, self.rubric))

    def test_rubric_owner_required(self):
        rubric = copy.deepcopy(self.rubric)
        del rubric["owner"]
        self.assertTrue(cr.validate_rubric(rubric))

    def test_build_takes_decider(self):
        assess = {c["criterion_id"]: {k: c[k] for k in ("score", "rationale", "evidence_refs")} for c in self.fit["criteria"]}
        fit = cr.build_fit_score(self.rubric, assess, self.fit["evidence"], "fit-9", "job-acme-001", "acme-robotics",
                                 "synthetic-decider", NOW)
        self.assertEqual(fit["decider"], "synthetic-decider")
        with self.assertRaises(cr.CompanyError):
            cr.build_fit_score(self.rubric, assess, self.fit["evidence"], "fit-9", "job-acme-001", "acme-robotics",
                               "pipeline-tool", NOW)


class Item5CompanyBinding(Base):
    def test_evidence_host_must_match_domain(self):
        doc = copy.deepcopy(self.research)
        doc["evidence"][0]["source"]["url"] = "https://acme-robotics.example.evil.test/about"
        self.assertTrue(has(cr.validate_company_research(doc), "domain"))
        doc = copy.deepcopy(self.research)
        doc["evidence"][1]["source"] = {"kind": "user_provided", "description": "memory"}
        self.assertTrue(has(cr.validate_company_research(doc), "domain"))

    def test_userinfo_trick_refused(self):
        doc = copy.deepcopy(self.research)
        doc["evidence"][0]["source"]["url"] = "https://acme-robotics.example@evil.test/about"
        self.assertTrue(has(cr.validate_company_research(doc), "domain"))

    def test_website_fact_required(self):
        doc = copy.deepcopy(self.research)
        doc["facts"] = [f for f in doc["facts"] if f["field"] != "website"]
        self.assertTrue(has(cr.validate_company_research(doc), "website"))

    def test_fit_company_must_match_research(self):
        self.assertEqual(cr.validate_fit_score(self.fit, self.rubric, NOW, self.research), [])
        research = copy.deepcopy(self.research)
        research["company_id"] = "northwind-labs"
        self.assertTrue(has(cr.validate_fit_score(self.fit, self.rubric, NOW, research), "company_id"))


class Item6NoRawExceptions(Base):
    def check(self, fn, *args):
        try:
            result = fn(*args)
        except (ap.ApplicationError, cr.CompanyError):
            return
        except (TypeError, AttributeError, KeyError, IndexError) as error:
            self.fail(f"raw {type(error).__name__}: {error}")
        self.assertTrue(result, "malformed input must yield problems")

    def test_application_malformed(self):
        for path, value in (("state_history.0.actor_type", []), ("state_history.0.state", []), ("state", {}),
                            ("human_attestation.channel", []), ("ready_approval.reviewer", []),
                            ("ready_approval", "abc"), ("human_attestation", "abc"), ("state_history", "abc"),
                            ("state_history.1", "abc"), ("closed_reason", [])):
            with self.subTest(path=path):
                app = copy.deepcopy(self.app)
                node = app
                *parents, last = path.split(".")
                for p in parents:
                    node = node[int(p)] if p.isdigit() else node[p]
                if last.isdigit():
                    node[int(last)] = value
                else:
                    node[last] = value
                self.check(ap.validate_application, app, NOW)

    def test_transition_malformed(self):
        for approval in ("abc", [], 5, None):
            with self.assertRaises(ap.ApplicationError):
                ap.transition(self.draft(), "ready", "human", OWNER, T0, profile=self.profile,
                              tailoring=self.tailoring, approval=approval)
        for actor_type in ([], {}, None):
            with self.assertRaises(ap.ApplicationError):
                ap.transition(self.draft(), "ready", actor_type, OWNER, T0)
        with self.assertRaises(ap.ApplicationError):
            ap.transition(self.draft(), [], "human", OWNER, T0)
        app = self.ready()
        with self.assertRaises(ap.ApplicationError):
            ap.transition(app, "submitted_by_human", "human", OWNER, T0 + timedelta(hours=1), attestation="abc")
        with self.assertRaises(ap.ApplicationError):
            ap.transition(app, "closed", "human", OWNER, T0 + timedelta(hours=1), closed_reason=[])

    def test_tailoring_malformed(self):
        for mutate in (lambda t: t["skills"].insert(0, []), lambda t: t["skills"].insert(0, {}),
                       lambda t: t["roles"][0].update(role_id=[]), lambda t: t["roles"][0]["bullets"][0].update(bullet_id=[]),
                       lambda t: t["roles"][0]["bullets"][0].update(op=[]), lambda t: t["roles"].append("x"),
                       lambda t: t.update(skills="abc")):
            t = copy.deepcopy(self.tailoring)
            mutate(t)
            self.check(ap.validate_cv_tailoring, t, self.profile)

    def test_fit_and_research_malformed(self):
        for mutate in (lambda f: f["criteria"][0].update(criterion_id=[]), lambda f: f["criteria"][0].update(evidence_refs="abc"),
                       lambda f: f.update(approval="abc"), lambda f: f.update(criteria="abc"),
                       lambda f: f["criteria"][0].update(score=[])):
            fit = copy.deepcopy(self.fit)
            mutate(fit)
            self.check(cr.validate_fit_score, fit, self.rubric)
        for mutate in (lambda d: d["facts"][0].update(field=[]), lambda d: d["facts"][0].update(evidence_refs=[[]]),
                       lambda d: d["facts"][0].update(value=[]), lambda d: d["evidence"][0].update(evidence_id=[])):
            doc = copy.deepcopy(self.research)
            mutate(doc)
            self.check(cr.validate_company_research, doc)
        self.check(cr.validate_company_research, "abc")
        self.check(ap.validate_interview_prep, "abc", load("story-bank.synthetic.json"))
        self.check(ap.validate_interview_prep, load("interview-prep.synthetic.json"), "abc")

    def test_dedup_and_prep_malformed(self):
        obs = load("company-observations.synthetic.json")
        obs["observations"][0]["name"] = []
        self.check(cr.validate_observations, obs)
        prep = load("interview-prep.synthetic.json")
        prep["items"][0]["story_refs"] = [[]]
        self.check(ap.validate_interview_prep, prep, load("story-bank.synthetic.json"))
        prep = load("interview-prep.synthetic.json")
        prep["items"][0]["talking_points"][0]["story_ref"] = []
        self.check(ap.validate_interview_prep, prep, load("story-bank.synthetic.json"))


class Item7Reword(Base):
    def errs(self, text):
        t = copy.deepcopy(self.tailoring)
        t["roles"][0]["bullets"][0]["text"] = text
        return ap.validate_cv_tailoring(t, self.profile)

    def test_swapped_figures_refused(self):
        self.assertTrue(self.errs("Reduced deployment time from 8 minutes to 40 minutes across 12 services"))

    def test_figure_moved_to_other_noun_refused(self):
        self.assertTrue(self.errs("Reduced deployment time from 40 services to 8 minutes across 12 minutes"))

    def test_reordered_figures_refused(self):
        self.assertTrue(self.errs("Reduced deployment time across 12 services from 40 minutes to 8 minutes"))

    def test_faithful_reword_accepted(self):
        self.assertEqual(self.errs("Reduced deployment time from 40 minutes to 8 minutes over 12 services"), [])


class Item8Prep(Base):
    def errs(self, text):
        prep = load("interview-prep.synthetic.json")
        prep["items"][0]["talking_points"][0]["text"] = text
        return ap.validate_interview_prep(prep, load("story-bank.synthetic.json"))

    def test_key_nouns_must_be_in_story(self):
        self.assertTrue(has(self.errs("Deployment time fell from 40 minutes to 8 minutes and revenue doubled"), "not in story"))

    def test_spelled_numbers_refused(self):
        self.assertTrue(has(self.errs("Deployment time fell from forty minutes to eight minutes"), "spelled"))


class Item10Dedup(Base):
    @staticmethod
    def obs(*pairs):
        head = {k: v for k, v in load("company-observations.synthetic.json").items() if k != "observations"}
        return {**head, "observations": [{"source_id": f"board-{i}", "ref": f"x-{i}", "name": n, "domain": d}
                                         for i, (n, d) in enumerate(pairs)]}

    def test_different_legal_form_same_domain_ambiguous(self):
        for a, b in (("Acme AG", "Acme Ltd"), ("Acme Inc", "Acme Co"), ("Acme SA", "Acme Ltd")):
            with self.subTest(a=a):
                out = cr.deduplicate_companies(self.obs((a, "acme.example"), (b, "acme.example")))
                self.assertEqual(len(out["clusters"]), 2)
                self.assertEqual(out["ambiguities"][0]["kind"], "different_legal_form")

    def test_missing_suffix_is_ambiguous_too(self):
        out = cr.deduplicate_companies(self.obs(("Acme", "acme.example"), ("Acme Ltd", "acme.example")))
        self.assertEqual(len(out["clusters"]), 2)

    def test_same_legal_form_variants_merge(self):
        out = cr.deduplicate_companies(self.obs(("Acme Ltd.", "acme.example"), ("ACME Limited", "acme.example")))
        self.assertEqual(len(out["clusters"]), 1)

    def test_tld_must_be_alphabetic(self):
        for domain in ("acme.ex4", "acme.123"):
            self.assertTrue(cr.validate_observations(self.obs(("Acme", domain))))


class Round3(Base):
    def test_prep_reversed_figure_pair_refused(self):
        prep = load("interview-prep.synthetic.json")
        bank = load("story-bank.synthetic.json")
        prep["items"][0]["talking_points"][0]["text"] = "Deployment time fell from 8 minutes to 40 minutes"
        self.assertTrue(has(ap.validate_interview_prep(prep, bank), "figure"))
        prep["items"][0]["talking_points"][0]["text"] = "Deployment time fell to 8 minutes"
        self.assertEqual(ap.validate_interview_prep(prep, bank), [])

    def test_approval_after_ready_event_refused(self):
        app = self.ready()
        app["ready_approval"]["approved_at"] = (T0 + timedelta(hours=2)).isoformat()
        self.assertTrue(has(ap.validate_application(app), "after the ready"))
        fixture = copy.deepcopy(self.app)
        fixture["ready_approval"]["approved_at"] = "2026-12-03T00:00:00Z"
        self.assertTrue(has(ap.validate_application(fixture), "after the ready"))
        approval = ap.approve_tailoring(self.tailoring, self.profile, REVIEWER, T0 + timedelta(hours=1), "app-x-001")
        with self.assertRaises(ap.ApplicationError):
            ap.transition(self.draft(), "ready", "human", OWNER, T0, profile=self.profile, tailoring=self.tailoring,
                          approval=approval)

    def test_reserved_denylist_is_whole_id_only(self):
        from tools.actor_ids import is_reserved_actor
        for rid in ("tool", "pipelinetool", "service-account", "svc-account", "github-actions", "ci-runner", "bots",
                    "agents", "tool2", "pipeline-tool", "new_application"):
            self.assertTrue(is_reserved_actor(rid), rid)
        for rid in ("travel-agent", "javascript-dev", "agent-smith", "scripted-owner", "synthetic-reviewer", "toolsmith"):
            self.assertFalse(is_reserved_actor(rid), rid)

    def test_ready_approval_carries_application_id(self):
        app = self.ready()
        self.assertEqual(app["ready_approval"]["application_id"], "app-x-001")
        app["ready_approval"]["application_id"] = "app-other-001"
        self.assertTrue(has(ap.validate_application(app), "application_id"))
        del app["ready_approval"]["application_id"]
        self.assertTrue(ap.validate_application(app))
        other = ap.approve_tailoring(self.tailoring, self.profile, REVIEWER, T0, "app-other-001")
        with self.assertRaises(ap.ApplicationError):
            ap.transition(self.draft(), "ready", "human", OWNER, T0, profile=self.profile, tailoring=self.tailoring,
                          approval=other)

    def test_genuine_bugs_surface_as_module_error(self):
        from unittest import mock
        with mock.patch.object(ap, "profile_hash", side_effect=KeyError("boom")):
            with self.assertRaises(ap.ApplicationError) as ctx:
                ap.validate_cv_tailoring(self.tailoring, self.profile)
            self.assertIn("KeyError", str(ctx.exception))
        with mock.patch.object(cr, "weighted_total", side_effect=IndexError("boom")):
            with self.assertRaises(cr.CompanyError) as ctx:
                cr.validate_fit_score(self.fit, self.rubric)
            self.assertIn("IndexError", str(ctx.exception))
        with mock.patch.object(ap, "profile_hash", side_effect=IndexError("boom")):
            with self.assertRaises(ap.ApplicationError) as ctx:
                ap.new_application("app-x-001", OWNER, "job-acme-001", "acme-robotics", self.profile, T0)
            self.assertIn("IndexError", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
