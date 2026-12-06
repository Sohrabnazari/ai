#!/usr/bin/env python3
"""Offline tests for N3 jobs, N4 content, X3 renderer and X4 voice adapters. Synthetic data only.

Regenerate fixtures with: WRITE_FIXTURES=1 python3 -m unittest tests.platform.test_n3_n4_x3_x4_adapters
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


jobs = load("career_jobs")
content = load("career_content")
media = load("media_adapters")

try:
    import jsonschema
except ImportError:  # optional
    jsonschema = None

REGISTRY = {"sources": [
    {"source_id": "src-board", "kind": "job_board", "base_url": "https://jobs.example.test", "collection": "fixture"},
    {"source_id": "src-company", "kind": "company_site", "base_url": "https://careers.example.test", "collection": "manual_import"},
]}
PROFILE = {"skills": ["python", "react", "typescript", "postgres"]}
RAW = [
    {"source_id": "src-board", "source_url": "https://jobs.example.test/p/1?utm_source=x#top", "company": "Example Co",
     "role_title": "Platform Engineer", "description": "Build Python and Postgres services."},
    {"source_id": "src-company", "source_url": "https://careers.example.test/roles/9", "company": "Example Co",
     "role_title": "Platform Engineer", "description": "Build  Python and\nPostgres services."},
    {"source_id": "src-board", "source_url": "https://JOBS.example.test/p/1/", "company": "Example Co",
     "role_title": "Platform Engineer", "description": "Build Python and Postgres services."},
    {"source_id": "src-board", "source_url": "https://jobs.example.test/p/2", "company": "Other Co",
     "role_title": "Frontend Engineer", "description": "React and TypeScript product work."},
]
CAPTURED = ["2026-01-01T00:00:00Z", "2026-01-02T00:00:00Z", "2026-01-03T00:00:00Z", "2026-01-04T00:00:00Z"]
COMPOSITION = {"composition_id": "smoke-001", "width": 1280, "height": 720, "fps": 24, "duration_seconds": 10,
               "pinned_versions": {"hyperframes": "ASSUMPTION-pin-at-live-spike", "ffmpeg": "ASSUMPTION-pin-at-live-spike"}}
CONSENT = {"consent_id": "consent-001", "voice_name": "synthetic-voice-a", "scopes": ["tts_synthesis"],
           "granted_by": "synthetic-owner", "granted_at": "2026-01-01T00:00:00Z", "owner_confirmed": True,
           "expires_at": "2027-01-01T00:00:00Z"}
RUBRIC = {"rubric_id": "listening-v1", "criteria": ["intelligibility", "naturalness", "pronunciation"],
          "scale_min": 1, "scale_max": 5, "pass_mean": 4.0}
NOW = "2026-06-01T00:00:00Z"


def build_imports():
    return [jobs.import_job(r, REGISTRY, c) for r, c in zip(RAW, CAPTURED)]


def build_fixtures():
    imports = build_imports()
    scorer = jobs.FakeFitScorer()
    deduped = [jobs.apply_fit_suggestion(r, scorer.score(r, PROFILE)) for r in jobs.deduplicate(imports)]
    d = content.new_draft("post", "t", "body", "d-1")
    d = content.approve(d, "synthetic-owner", "human", "2026-01-05T00:00:00Z")
    published = content.record_published(d, "synthetic-owner", "2026-01-06T00:00:00Z")
    drafts = [
        content.build_story({"title": "Synthetic story", "situation": "s", "task": "t", "action": "a", "result": "r"},
                            "d-story", ["ach_example"]),
        content.draft_post("Synthetic topic", ["point one", "point two"], "d-post"),
        content.draft_reply("reply", "https://example.test/post/1", ["thanks"], "d-reply"),
        published,
    ]
    _, render_ev = media.FakeRenderer().render(COMPOSITION)
    _, voice_ev = media.FakeVoice().run({"scope": "tts_synthesis", "voice_name": "synthetic-voice-a", "language": "en",
                                         "text": "synthetic line"}, CONSENT, NOW)
    fixture_eval = media.record_language_evaluation(
        "fa", RUBRIC, {"intelligibility": 5, "naturalness": 5, "pronunciation": 5},
        {"kind": "fixture", "label": "synthetic placeholder, not a listener"})
    return {
        "n3-job-registry.json": REGISTRY, "n3-job-imports-deduped.json": deduped,
        "n3-aihawk-compatibility.json": jobs.track_compatibility([
            {"capability": c, "status": "fixture_only"} for c in jobs.CAPABILITIES]),
        "n4-content-drafts.json": drafts, "x3-render-evidence.json": render_ev,
        "x4-consent.json": CONSENT, "x4-voice-evidence.json": voice_ev,
        "x4-language-evaluation-fa.json": fixture_eval,
    }


def dump(obj):
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


class FixtureTests(unittest.TestCase):
    def test_fixtures_match_generators(self):
        built = build_fixtures()
        if os.environ.get("WRITE_FIXTURES"):
            for name, obj in built.items():
                (FIX / name).write_text(dump(obj), encoding="utf-8")
        for name, obj in built.items():
            self.assertEqual((FIX / name).read_text(encoding="utf-8"), dump(obj), name)

    @unittest.skipUnless(jsonschema, "jsonschema not installed")
    def test_schemas(self):
        def schema(n):
            return json.loads((ROOT / "schemas" / n).read_text())
        opp = schema("career-opportunity.schema.json")
        imp = schema("career-job-import.schema.json")
        imp["properties"]["opportunity"] = opp
        for r in json.loads((FIX / "n3-job-imports-deduped.json").read_text()):
            jsonschema.validate(r, imp)
        for dr in json.loads((FIX / "n4-content-drafts.json").read_text()):
            jsonschema.validate(dr, schema("career-content-draft.schema.json"))
        ms = schema("media-adapter-evidence.schema.json")
        for n in ("x3-render-evidence.json", "x4-voice-evidence.json", "x4-language-evaluation-fa.json"):
            jsonschema.validate(json.loads((FIX / n).read_text()), ms)


class JobTests(unittest.TestCase):
    def test_import_has_url_and_hash(self):
        r = build_imports()[0]
        self.assertEqual(r["source_url"], "https://jobs.example.test/p/1")
        self.assertEqual(len(r["content_sha256"]), 64)
        self.assertEqual(r["submission_state"], "not_submitted")

    def test_missing_url_or_description_rejected(self):
        for bad in ({"source_url": None}, {"description": " "}, {"source_id": "unknown"}, {"source_url": "ftp://x/y"}):
            raw = dict(RAW[0], **bad)
            with self.assertRaises(jobs.JobContractError):
                jobs.import_job(raw, REGISTRY, CAPTURED[0])

    def test_missing_hash_rejected(self):
        r = build_imports()[0]
        for mutate in ({"content_sha256": ""}, {"content_sha256": "0" * 64}, {"source_url": ""}):
            with self.assertRaises(jobs.JobContractError):
                jobs.validate_import_record(dict(r, **mutate))

    def test_dedup_collapses_and_is_order_independent(self):
        recs = build_imports()
        a = jobs.deduplicate(recs)
        b = jobs.deduplicate(list(reversed(recs)))
        self.assertEqual(len(a), 2)
        self.assertEqual(a, b)
        merged = next(r for r in a if r["opportunity"]["company"] == "Example Co")
        self.assertEqual(merged["alternate_source_urls"], ["https://careers.example.test/roles/9"])
        self.assertEqual(merged["source_url"], "https://jobs.example.test/p/1")

    def test_nothing_can_be_marked_submitted(self):
        with self.assertRaises(jobs.JobContractError):
            jobs.mark_submitted(build_imports()[0])
        r = dict(build_imports()[0], submission_state="submitted")
        with self.assertRaises(jobs.JobContractError):
            jobs.validate_import_record(r)
        with self.assertRaises(jobs.JobContractError):
            jobs.deduplicate([r])

    def test_unattended_collection_rejected(self):
        reg = copy.deepcopy(REGISTRY)
        reg["sources"][0]["collection"] = "crawler"
        with self.assertRaises(jobs.JobContractError):
            jobs.validate_registry(reg)

    def test_fit_score_is_suggestion_only(self):
        r = build_imports()[3]
        out = jobs.apply_fit_suggestion(r, jobs.FakeFitScorer().score(r, PROFILE))
        self.assertEqual(out["fit_suggestion"]["score"], 50.0)
        self.assertEqual(out["opportunity"]["assessment"]["decision"], "not_assessed")
        self.assertEqual(out["opportunity"]["assessment"]["review_state"], "pending")

    def test_compatibility_needs_evidence_for_live(self):
        with self.assertRaises(jobs.JobContractError):
            jobs.track_compatibility([{"capability": "discovery", "status": "live_verified"}])
        row = jobs.track_compatibility([{"capability": "discovery", "status": "fixture_only"}])["rows"][0]
        self.assertEqual(row["note"], jobs.LIVE_EVIDENCE_MARKER)


class ContentTests(unittest.TestCase):
    def draft(self):
        return content.new_draft("post", "t", "hello", "d-1")

    def test_cannot_publish_without_approval(self):
        with self.assertRaises(content.ContentError):
            content.record_published(self.draft(), "me", "2026-01-01T00:00:00Z")

    def test_tool_cannot_approve(self):
        with self.assertRaises(content.ContentError):
            content.approve(self.draft(), "agent", "tool", "2026-01-01T00:00:00Z")

    def test_edit_after_approval_invalidates(self):
        a = content.approve(self.draft(), "me", "human", "2026-01-01T00:00:00Z")
        edited = dict(a, body="changed", content_sha256=content.content_hash("changed"))
        with self.assertRaises(content.ContentError):
            content.record_published(edited, "me", "2026-01-02T00:00:00Z")
        with self.assertRaises(content.ContentError):
            content.validate_draft(dict(edited, state="published", publication={"published_by": "me", "published_at": "x", "manual": True}))
        self.assertEqual(content.edit(a, "changed")["state"], "draft")

    def test_forged_published_state_rejected(self):
        with self.assertRaises(content.ContentError):
            content.validate_draft(dict(self.draft(), state="published"))
        with self.assertRaises(content.ContentError):
            content.validate_draft(dict(self.draft(), auto_publish=True))

    def test_happy_path_and_workflows(self):
        a = content.approve(self.draft(), "me", "human", "2026-01-01T00:00:00Z")
        p = content.record_published(a, "me", "2026-01-02T00:00:00Z")
        content.validate_draft(p)
        self.assertTrue(p["publication"]["manual"])

    def test_story_needs_all_star_answers(self):
        with self.assertRaises(content.ContentError):
            content.build_story({"situation": "s", "task": "t", "action": "a"}, "d", [])
        self.assertEqual(len(content.interview_questions()), 4)

    def test_reply_needs_parent_and_profile_is_suggestion_only(self):
        with self.assertRaises(content.ContentError):
            content.new_draft("comment", "c", "x", "d")
        sugg = content.optimize_profile({"headline": "Engineer", "about": "I build things"}, ["Python"])
        self.assertTrue(sugg and all(s["applied"] is False and s["state"] == "draft" for s in sugg))

    def test_calendar_deterministic(self):
        c = content.build_calendar(["a", "b", "c"], "2026-03-02", 2)
        self.assertEqual([i["date"] for i in c], ["2026-03-02", "2026-03-04", "2026-03-09"])
        self.assertEqual(c, content.build_calendar(["a", "b", "c"], "2026-03-02", 2))


class RendererTests(unittest.TestCase):
    def test_deterministic_and_smoke_passes(self):
        r = media.FakeRenderer()
        o1, e1 = r.render(COMPOSITION)
        o2, e2 = r.render(copy.deepcopy(COMPOSITION))
        self.assertEqual(e1["output_sha256"], e2["output_sha256"])
        self.assertEqual(o1, o2)
        self.assertEqual(media.smoke_check(o1, e1), [])
        self.assertEqual(e1["claims"]["frame_count"], 240)

    def test_different_input_changes_hash(self):
        _, e1 = media.FakeRenderer().render(COMPOSITION)
        _, e2 = media.FakeRenderer().render(dict(COMPOSITION, fps=25))
        self.assertNotEqual(e1["output_sha256"], e2["output_sha256"])

    def test_smoke_detects_tampering(self):
        o, e = media.FakeRenderer().render(COMPOSITION)
        self.assertTrue(media.smoke_check(o[:-32], e))
        self.assertTrue(media.smoke_check(o[:-1] + b"x", e))
        e2 = copy.deepcopy(e)
        e2["claims"]["duration_seconds"] = 20
        self.assertTrue(media.smoke_check(o, e2))
        e3 = dict(e, runtime_quality_claimed=True)
        self.assertTrue(media.smoke_check(o, e3))

    def test_unpinned_or_out_of_range_rejected(self):
        for bad in (dict(COMPOSITION, duration_seconds=5), dict(COMPOSITION, pinned_versions={"hyperframes": "x"}),
                    {k: v for k, v in COMPOSITION.items() if k != "fps"}):
            with self.assertRaises(media.MediaAdapterError):
                media.FakeRenderer().render(bad)

    def test_persian_unverified_and_marker(self):
        _, e = media.FakeRenderer().render(COMPOSITION)
        self.assertEqual(e["persian_rtl_captions"], "unverified")
        self.assertEqual(e["live_evidence"], media.LIVE_EVIDENCE_MARKER)


class VoiceTests(unittest.TestCase):
    REQ = {"scope": "tts_synthesis", "voice_name": "synthetic-voice-a", "language": "en", "text": "x"}

    def run_voice(self, consent, req=None):
        return media.FakeVoice().run(req or self.REQ, consent, NOW)

    def test_runs_with_consent_and_is_deterministic(self):
        o1, e1 = self.run_voice(CONSENT)
        o2, e2 = self.run_voice(copy.deepcopy(CONSENT))
        self.assertEqual((o1, e1), (o2, e2))
        self.assertEqual(e1["consent_id"], "consent-001")
        self.assertIn("AGPL-3.0", json.dumps(e1["license_inventory"]))

    def test_refuses_without_consent(self):
        with self.assertRaises(media.ConsentError):
            self.run_voice(None)

    def test_refuses_wrong_voice_scope_expired_revoked_unconfirmed(self):
        cases = [
            (CONSENT, dict(self.REQ, voice_name="other-voice")),
            (CONSENT, dict(self.REQ, scope="voice_cloning")),
            (dict(CONSENT, expires_at="2026-01-02T00:00:00Z"), None),
            (dict(CONSENT, revoked_at="2026-02-01T00:00:00Z"), None),
            (dict(CONSENT, owner_confirmed=False), None),
            ({k: v for k, v in CONSENT.items() if k != "scopes"}, None),
        ]
        for consent, req in cases:
            with self.assertRaises(media.ConsentError, msg=str(consent) + str(req)):
                self.run_voice(consent, req)

    def test_language_eval_records_rubric_and_result(self):
        s = {"intelligibility": 4, "naturalness": 4, "pronunciation": 5}
        human = {"kind": "human_listener", "evaluator_id": "synthetic-listener", "native_language": "en"}
        rec = media.record_language_evaluation("en", RUBRIC, s, human)
        self.assertEqual(rec["rubric"], RUBRIC)
        self.assertEqual(rec["status"], "attested_pass")
        self.assertFalse(rec["runtime_quality_claimed"])

    def test_fixture_evaluator_never_verifies_and_missing_is_not_collected(self):
        s = {"intelligibility": 5, "naturalness": 5, "pronunciation": 5}
        self.assertEqual(media.record_language_evaluation("fa", RUBRIC, s, {"kind": "fixture"})["status"], "fixture_only")
        none = media.record_language_evaluation("fa", RUBRIC, None, None)
        self.assertEqual((none["status"], none["live_evidence"]), ("not_collected", media.LIVE_EVIDENCE_MARKER))

    def test_language_eval_rejects_bad_input(self):
        human = {"kind": "human_listener", "evaluator_id": "x", "native_language": "fa"}
        for scores, ev in (({"intelligibility": 5}, human),
                           ({"intelligibility": 9, "naturalness": 1, "pronunciation": 1}, human),
                           ({"intelligibility": 5, "naturalness": 5, "pronunciation": 5}, {"kind": "human_listener", "evaluator_id": "x", "native_language": "en"}),
                           ({"intelligibility": 5, "naturalness": 5, "pronunciation": 5}, {"kind": "model"}),
                           ({"intelligibility": 5, "naturalness": 5, "pronunciation": 5}, {"kind": "human_listener", "native_language": "fa"}),
                           ({"intelligibility": True, "naturalness": 5, "pronunciation": 5}, human)):
            with self.assertRaises(media.MediaAdapterError):
                media.record_language_evaluation("fa", RUBRIC, scores, ev)
        with self.assertRaises(media.MediaAdapterError):
            media.record_language_evaluation("fa", {"rubric_id": "x"}, None, None)


class ReviewFixTests(unittest.TestCase):
    REQ = VoiceTests.REQ

    def voice(self, consent, now=NOW, req=None):
        return media.FakeVoice().run(req or self.REQ, consent, now)

    def test_expiry_uses_aware_datetimes(self):
        c = dict(CONSENT, expires_at="2026-12-06T10:00:00Z")
        with self.assertRaises(media.ConsentError):  # 09:00-05:00 is 14:00Z, after expiry
            self.voice(c, "2026-12-06T09:00:00-05:00")
        self.voice(c, "2026-12-06T09:59:59Z")
        for now in ("2026-12-06T10:00:00Z", "2026-12-06T10:00:00+00:00"):
            with self.assertRaises(media.ConsentError):
                self.voice(c, now)
        with self.assertRaises(media.ConsentError):
            self.voice(c, "2026-12-06T09:00:00")  # naive now
        with self.assertRaises(media.ConsentError):
            self.voice(dict(CONSENT, expires_at="2030-01-01T00:00:00"), NOW)  # naive expiry

    def test_scopes_must_be_list_of_strings(self):
        with self.assertRaises(media.ConsentError):
            media.validate_consent(dict(CONSENT, scopes="voice_cloning"), "synthetic-voice-a", "cloning", NOW)
        with self.assertRaises(media.ConsentError):
            self.voice(dict(CONSENT, scopes=["tts_synthesis", 3]))

    def test_future_grant_rejected(self):
        with self.assertRaises(media.ConsentError):
            self.voice(dict(CONSENT, granted_at="2030-01-01T00:00:00Z"))

    def test_duration_must_be_positive_int(self):
        for bad in (10.5, 12.0, "12", True, -12):
            with self.assertRaises(media.MediaAdapterError):
                media.FakeRenderer().render(dict(COMPOSITION, duration_seconds=bad))
        with self.assertRaises(media.MediaAdapterError):
            media.FakeRenderer().render(dict(COMPOSITION, width=1280.5))

    def test_floating_pins_rejected_placeholders_flagged(self):
        for v in ("latest", "^1.2.0", "main", "*", " "):
            with self.assertRaises(media.MediaAdapterError):
                media.FakeRenderer().render(dict(COMPOSITION, pinned_versions={"hyperframes": v, "ffmpeg": "7.0.2"}))
        _, ev = media.FakeRenderer().render(dict(COMPOSITION, pinned_versions={"hyperframes": "1.2.3", "ffmpeg": "7.0.2"}))
        self.assertFalse(ev["pins_are_placeholders"])
        _, ev = media.FakeRenderer().render(COMPOSITION)
        self.assertTrue(ev["pins_are_placeholders"])

    def test_smoke_checks_dimensions_and_composition_hash(self):
        o, e = media.FakeRenderer().render(COMPOSITION)
        self.assertEqual(media.smoke_check(o, e, COMPOSITION), [])
        self.assertTrue(media.smoke_check(o, e, dict(COMPOSITION, width=640)))
        e2 = copy.deepcopy(e)
        e2["composition_sha256"] = "0" * 64
        self.assertTrue(media.smoke_check(o, e2, COMPOSITION))
        e3 = copy.deepcopy(e)
        e3["claims"]["width"] = 1
        self.assertTrue(media.smoke_check(o, e3, COMPOSITION))

    def test_smoke_reports_missing_keys_without_raising(self):
        o, e = media.FakeRenderer().render(COMPOSITION)
        e2 = copy.deepcopy(e)
        del e2["claims"]["height"]
        self.assertTrue(media.smoke_check(o, e2))
        e3 = {k: v for k, v in e.items() if k != "output_sha256"}
        self.assertTrue(media.smoke_check(o, e3))
        self.assertTrue(media.smoke_check(o, {}))

    def test_dedup_same_hash_different_company_stays_distinct(self):
        a = dict(RAW[0], company="Alpha Co", source_url="https://jobs.example.test/a")
        b = dict(RAW[0], company="Beta Co", source_url="https://jobs.example.test/b")
        recs = [jobs.import_job(a, REGISTRY, CAPTURED[0]), jobs.import_job(b, REGISTRY, CAPTURED[0])]
        out = jobs.deduplicate(recs)
        self.assertEqual(len(out), 2)
        self.assertTrue(all(r["possible_duplicate_of"] for r in out))
        self.assertEqual(out, jobs.deduplicate(list(reversed(recs))))

    def test_dedup_same_url_and_time_different_company_is_order_independent(self):
        a = jobs.import_job(dict(RAW[0], company="Alpha Co", description="one"), REGISTRY, CAPTURED[0])
        b = jobs.import_job(dict(RAW[0], company="Beta Co", description="one"), REGISTRY, CAPTURED[0])
        c = jobs.import_job(dict(RAW[0], company="Gamma Co", description="two"), REGISTRY, CAPTURED[0])
        import itertools
        results = {json.dumps(jobs.deduplicate(list(p)), sort_keys=True) for p in itertools.permutations([a, b, c])}
        self.assertEqual(len(results), 1)

    def test_captured_at_compared_as_aware_datetime(self):
        early = jobs.import_job(RAW[0], REGISTRY, "2026-01-01T12:00:00+05:00")  # 07:00Z
        late = jobs.import_job(dict(RAW[2]), REGISTRY, "2026-01-01T09:00:00Z")
        self.assertEqual(jobs.deduplicate([late, early])[0]["opportunity"]["captured_at"], "2026-01-01T12:00:00+05:00")
        bad = copy.deepcopy(early)
        bad["opportunity"]["captured_at"] = "2026-01-01T12:00:00"
        with self.assertRaises(jobs.JobContractError):
            jobs.deduplicate([bad])

    def test_approve_only_from_draft_or_proposed(self):
        d = content.new_draft("post", "t", "hello", "d-1")
        a = content.approve(d, "me", "human", "2026-01-01T00:00:00Z")
        p = content.record_published(a, "me", "2026-01-02T00:00:00Z")
        for state_draft in (p, dict(d, state="rejected"), a):
            with self.assertRaises(content.ContentError):
                content.approve(state_draft, "me", "human", "2026-01-03T00:00:00Z")
        content.approve(dict(d, state="proposed"), "me", "human", "2026-01-03T00:00:00Z")

    def test_edit_clears_approval_and_publication(self):
        d = content.new_draft("post", "t", "hello", "d-1")
        a = content.approve(d, "me", "human", "2026-01-01T00:00:00Z")
        p = content.record_published(a, "me", "2026-01-02T00:00:00Z")
        e = content.edit(p, "changed")
        self.assertEqual((e["state"], e["approval"], e["publication"]), ("draft", None, None))
        content.validate_draft(e)


if __name__ == "__main__":
    unittest.main()
