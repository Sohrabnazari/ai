import copy, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import approval_binding as ab  # noqa: E402
import brain_contracts as bc  # noqa: E402
import research_harvest as rh  # noqa: E402

try:
    import jsonschema
except ImportError:  # CI may not have it; the logic tests still run
    jsonschema = None

T0, T1, T2 = "2026-12-06T09:00:00Z", "2026-12-06T10:00:00Z", "2026-12-06T12:00:00Z"
EXPIRES = "2026-12-07T09:00:00Z"
POLICY = "policy-1"
SOURCES = json.loads((ROOT / "registry/agent-research-sources.json").read_text(encoding="utf-8"))["sources"]
EXAMPLE = json.loads((ROOT / "registry/research-harvest.example.json").read_text(encoding="utf-8"))
H1, H2 = bc.sha256_text("snapshot one"), bc.sha256_text("snapshot two")


SID = SOURCES[0]["id"]


def registry(license_status="verified"):
    return [{**SOURCES[0], "license_status": license_status}] + SOURCES[1:]


def ingest(ledger, h=H1, license_status="verified", at=T0):
    return rh.intake_source(ledger, SID, registry=registry(license_status), content_hash=h, received_at=at)


def task(**over):
    t = {"task_id": "task-7", "project_id": "project-alpha", "status": "done", "consent": "granted",
         "redaction_checked": True, "sensitivity": "internal",
         "evidence": [{"kind": "test_run", "ref": "tests/x.py", "digest": bc.sha256_text("run")}],
         "learnings": [{"title": "Pin versions", "content": "Pin tool versions in lockfiles."}]}
    t.update(over)
    return t


LEDGERS = {}


def learning(**over):
    led, cands = rh.harvest_task([], task(**over), proposer="agent-dev", created_at=T0)
    LEDGERS[cands[0]["id"]] = led
    return cands[0]


def approved(cand, to_scope="project", widen=False, approver="human-1"):
    req = rh.request_promotion(cand, request_id="r1", requester="agent-dev", to_scope=to_scope, policy_version=POLICY,
                               requested_at=T0, expires_at=EXPIRES, allow_widening=widen)
    return ab.decide(req, approver=approver, approve=True, reason="ok", decided_at=T1)


def promote(cand, appr, to_scope="project", widen=False, **kw):
    if "ledger" not in kw:
        kw["ledger"] = LEDGERS[cand["id"]]
    kw.setdefault("now", T1)
    return rh.promote(cand, appr, to_scope=to_scope, policy_version=POLICY, promoted_at=T2, allow_widening=widen, **kw)


class IntakeTests(unittest.TestCase):
    def test_same_source_and_hash_is_a_noop(self):
        led, r1, created1 = ingest([])
        led2, r2, created2 = ingest(led, at=T1)
        self.assertTrue(created1)
        self.assertFalse(created2)
        self.assertEqual(led2, led)
        self.assertEqual(r2, r1)

    def test_changed_hash_adds_revision_and_supersedes(self):
        led, _, _ = ingest([])
        led, r2, created = ingest(led, H2, at=T1)
        self.assertTrue(created)
        self.assertEqual((r2["revision"], r2["supersedes_revision"]), (2, 1))

    def test_refuses_non_metadata_runtime_or_bad_hash(self):
        for patch in ({"intake_mode": "manual-experiment-only"}, {"runtime_dependency": True}, {"license_status": "ok"}):
            with self.assertRaises(rh.IngestionError):
                rh.intake_source([], SID, registry=[{**registry()[0], **patch}], content_hash=H1, received_at=T0)
        with self.assertRaises(rh.IngestionError):
            ingest([], "abc")
        with self.assertRaises(rh.IngestionError):
            rh.intake_source([], "not-in-registry", registry=registry(), content_hash=H1, received_at=T0)

    def test_input_ledger_not_mutated(self):
        led = []
        ingest(led)
        self.assertEqual(led, [])

    def test_pattern_needs_a_receipt(self):
        with self.assertRaises(rh.IngestionError):
            rh.propose_pattern([], source_id="nope", proposer="a", project_id="p", title="t", content="c",
                               sensitivity="internal", redaction_checked=True, consent="granted", created_at=T0)


class HarvestTests(unittest.TestCase):
    def test_harvest_is_idempotent(self):
        led, c1 = rh.harvest_task([], task(), proposer="agent-dev", created_at=T0)
        led2, c2 = rh.harvest_task(led, task(), proposer="agent-dev", created_at=T1)
        self.assertEqual(len(c1), 1)
        self.assertEqual((c2, led2), ([], led))

    def test_candidate_carries_provenance_and_review_status(self):
        c = learning()
        self.assertEqual(c["review_status"], "proposed")
        self.assertEqual(c["provenance"]["task_id"], "task-7")
        self.assertEqual(c["scope"], "project")
        self.assertTrue(c["provenance"]["evidence"])
        self.assertEqual(rh.validate_candidate(c), [])

    def test_refuses_incomplete_or_unfinished_tasks(self):
        bad = [{"status": "in_progress"}, {"evidence": []}, {"learnings": []}, {"task_id": ""}, {"project_id": ""},
               {"evidence": [{"kind": "k", "ref": "r", "digest": "bad"}]}]
        for over in bad:
            with self.assertRaises(rh.HarvestError, msg=str(over)):
                rh.harvest_task([], task(**over), proposer="agent-dev", created_at=T0)

    def test_changed_task_output_adds_revision(self):
        led, _ = rh.harvest_task([], task(), proposer="agent-dev", created_at=T0)
        changed = task(learnings=[{"title": "Pin versions", "content": "Pin and review."}])
        led, cands = rh.harvest_task(led, changed, proposer="agent-dev", created_at=T1)
        self.assertEqual(len(cands), 1)
        self.assertEqual(led[-1]["revision"], 2)


class PromotionTests(unittest.TestCase):
    def test_happy_path_in_scope(self):
        c = learning()
        out = promote(c, approved(c))
        self.assertEqual((out["review_status"], out["scope"], out["state"]), ("promoted", "project", "promoted"))
        self.assertEqual(rh.validate_candidate(out), [])
        self.assertEqual(c["review_status"], "proposed")

    def test_no_approval_no_promotion(self):
        c = learning()
        req = rh.request_promotion(c, request_id="r1", requester="agent-dev", to_scope="project", policy_version=POLICY,
                                   requested_at=T0, expires_at=EXPIRES)
        with self.assertRaises(bc.PromotionError):
            promote(c, req)

    def test_denied_approval_refused(self):
        c = learning()
        req = rh.request_promotion(c, request_id="r1", requester="agent-dev", to_scope="project", policy_version=POLICY,
                                   requested_at=T0, expires_at=EXPIRES)
        denied = ab.decide(req, approver="human-1", approve=False, reason="no", decided_at=T1)
        with self.assertRaises(bc.PromotionError):
            promote(c, denied)

    def test_changed_candidate_invalidates_approval(self):
        c = learning()
        appr = approved(c)
        for field, value in (("content", "Different advice."), ("title", "Other"), ("consent", "denied")):
            edited = copy.deepcopy(c)
            edited[field] = value
            if field == "content":
                edited["content_hash"] = bc.sha256_text(value)
            with self.assertRaises(bc.PromotionError, msg=field):
                promote(edited, appr)
        tampered = copy.deepcopy(c)
        tampered["content"] = "Different advice."
        with self.assertRaises(bc.PromotionError):
            promote(tampered, appr)

    def test_changed_provenance_invalidates_approval(self):
        c = learning()
        appr = approved(c)
        edited = copy.deepcopy(c)
        edited["provenance"]["task_id"] = "task-other"
        with self.assertRaises(bc.PromotionError):
            promote(edited, appr)

    def test_self_and_agent_approval_refused(self):
        c = learning()
        req = rh.request_promotion(c, request_id="r1", requester="agent-dev", to_scope="project", policy_version=POLICY,
                                   requested_at=T0, expires_at=EXPIRES)
        with self.assertRaises(PermissionError):
            ab.decide(req, approver="agent-dev", approve=True, reason="x", decided_at=T1)
        with self.assertRaises(PermissionError):
            ab.decide(req, approver="bot", approve=True, reason="x", decided_at=T1, approver_is_agent=True)

    def test_proposer_cannot_be_the_approver(self):
        c = learning()
        req = rh.request_promotion(c, request_id="r1", requester="human-2", to_scope="project", policy_version=POLICY,
                                   requested_at=T0, expires_at=EXPIRES)
        appr = ab.decide(req, approver="agent-dev", approve=True, reason="x", decided_at=T1)
        with self.assertRaises(bc.PromotionError):
            promote(c, appr)

    def test_expired_and_policy_change_refused(self):
        c = learning()
        appr = approved(c)
        with self.assertRaises(bc.PromotionError):
            promote(c, appr, now="2026-12-09T00:00:00Z")
        with self.assertRaises(bc.PromotionError):
            rh.promote(c, appr, to_scope="project", policy_version="policy-2", promoted_at=T2, now=T1,
                       ledger=LEDGERS[c["id"]])

    def test_invalidated_approval_refused(self):
        c = learning()
        with self.assertRaises(bc.PromotionError):
            promote(c, ab.invalidate(approved(c), "edited"))

    def test_unredacted_candidate_refused(self):
        c = learning(redaction_checked=False)
        with self.assertRaises(bc.PromotionError):
            promote(c, approved(c))


class ScopeTests(unittest.TestCase):
    def test_widening_needs_explicit_flag(self):
        c = learning()
        with self.assertRaises(rh.ScopeError):
            rh.request_promotion(c, request_id="r", requester="agent-dev", to_scope="global", policy_version=POLICY,
                                 requested_at=T0, expires_at=EXPIRES)
        in_scope = approved(c)
        with self.assertRaises(rh.ScopeError):
            promote(c, in_scope, to_scope="global")

    def test_in_scope_approval_does_not_cover_global(self):
        c = learning()
        appr = approved(c, to_scope="project")
        with self.assertRaises(bc.PromotionError):
            promote(c, appr, to_scope="global", widen=True)

    def test_explicit_widening_promotes_via_b6(self):
        c = learning()
        out = promote(c, approved(c, to_scope="global", widen=True), to_scope="global", widen=True)
        self.assertEqual((out["scope"], out["state"], out["review_status"]), ("global", "promoted", "promoted"))
        self.assertTrue(bc.authorize_global_read(out))

    def test_cannot_narrow_or_use_unknown_scope(self):
        c = learning()
        with self.assertRaises(rh.ScopeError):
            rh.request_promotion(c, request_id="r", requester="a", to_scope="private", policy_version=POLICY,
                                 requested_at=T0, expires_at=EXPIRES)
        with self.assertRaises(rh.ScopeError):
            rh.request_promotion(c, request_id="r", requester="a", to_scope="team", policy_version=POLICY,
                                 requested_at=T0, expires_at=EXPIRES)

    def test_widening_flag_on_equal_scope_refused(self):
        with self.assertRaises(rh.ScopeError):
            rh.request_promotion(learning(), request_id="r", requester="a", to_scope="project", policy_version=POLICY,
                                 requested_at=T0, expires_at=EXPIRES, allow_widening=True)

    def test_project_identity_is_preserved(self):
        c = learning()
        out = promote(c, approved(c))
        self.assertEqual(out["project_id"], "project-alpha")


class LicenseConsentTests(unittest.TestCase):
    def pattern(self, license_status, consent):
        led, _, _ = ingest([], license_status=license_status)
        c = rh.propose_pattern(led, source_id=SID, proposer="agent-research", project_id="project-alpha",
                               title="Compare vocab", content="Tabulate tool names.", sensitivity="internal",
                               redaction_checked=True, consent=consent, created_at=T0)
        return led, c

    def test_unknown_or_restricted_license_blocks_request_and_promotion(self):
        for lic in ("unknown", "restricted"):
            _, c = self.pattern(lic, "granted")
            with self.assertRaises(bc.PromotionError):
                rh.request_promotion(c, request_id="r", requester="a", to_scope="project", policy_version=POLICY,
                                     requested_at=T0, expires_at=EXPIRES)
        led, ok = self.pattern("verified", "granted")
        forged = approved(ok)
        c = copy.deepcopy(ok)
        c["license_status"] = "unknown"
        with self.assertRaises(bc.PromotionError):
            promote(c, forged, ledger=led)

    def test_unknown_or_denied_consent_blocks(self):
        for consent in ("unknown", "denied"):
            _, c = self.pattern("verified", consent)
            with self.assertRaises(bc.PromotionError):
                rh.request_promotion(c, request_id="r", requester="a", to_scope="project", policy_version=POLICY,
                                     requested_at=T0, expires_at=EXPIRES)

    def test_verified_and_granted_promotes(self):
        led, c = self.pattern("verified", "granted")
        self.assertEqual(promote(c, approved(c), ledger=led)["review_status"], "promoted")

    def test_source_change_makes_candidate_stale(self):
        led, c = self.pattern("verified", "granted")
        appr = approved(c)
        led2, _, _ = ingest(led, H2, at=T1)
        self.assertEqual(rh.mark_stale([c], led2)[0]["review_status"], "stale")
        with self.assertRaises(bc.PromotionError):
            promote(c, appr, ledger=led2)
        with self.assertRaises(bc.PromotionError):
            promote(rh.mark_stale([c], led2)[0], appr, ledger=led2)

    def test_task_learning_default_consent_unknown_blocks(self):
        c = learning(consent="unknown")
        with self.assertRaises(bc.PromotionError):
            rh.request_promotion(c, request_id="r", requester="a", to_scope="project", policy_version=POLICY,
                                 requested_at=T0, expires_at=EXPIRES)

    def test_missing_provenance_blocks(self):
        c = learning()
        c["provenance"]["evidence"] = []
        with self.assertRaises(bc.PromotionError):
            rh.request_promotion(c, request_id="r", requester="a", to_scope="project", policy_version=POLICY,
                                 requested_at=T0, expires_at=EXPIRES)


class ReviewFixTests(unittest.TestCase):
    def test_consent_change_adds_revision_and_stales_old_candidate(self):
        led, old = rh.harvest_task([], task(consent="unknown"), proposer="agent-dev", created_at=T0)
        led, new = rh.harvest_task(led, task(consent="granted"), proposer="agent-dev", created_at=T1)
        self.assertEqual((len(new), led[-1]["revision"]), (1, 2))
        self.assertEqual(rh.mark_stale(old, led)[0]["review_status"], "stale")
        self.assertEqual(rh.mark_stale(new, led)[0]["review_status"], "proposed")

    def test_scope_sensitivity_redaction_change_add_revisions(self):
        led, _ = rh.harvest_task([], task(), proposer="a", created_at=T0)
        for over in ({"scope": "private"}, {"sensitivity": "public"}, {"redaction_checked": False}):
            led2, new = rh.harvest_task(led, task(**over), proposer="a", created_at=T1)
            self.assertEqual(len(new), 1, over)

    def test_license_change_with_same_hash_is_recorded_and_blocks(self):
        led, _, _ = ingest([])
        c = rh.propose_pattern(led, source_id=SID, proposer="agent-research", project_id="project-alpha", title="t",
                               content="c", sensitivity="internal", redaction_checked=True, consent="granted",
                               created_at=T0)
        appr = approved(c)
        led2, receipt, created = ingest(led, license_status="restricted", at=T1)
        self.assertTrue(created)
        self.assertEqual((receipt["revision"], receipt["license_status"]), (2, "restricted"))
        self.assertEqual(rh.mark_stale([c], led2)[0]["review_status"], "stale")
        with self.assertRaises(bc.PromotionError):
            promote(c, appr, ledger=led2)

    def test_license_comes_from_the_registry(self):
        led, receipt, _ = ingest([], license_status="restricted")
        self.assertEqual(receipt["license_status"], "restricted")

    def test_global_scope_task_is_refused(self):
        for scope in ("global", "team"):
            with self.assertRaises(rh.HarvestError):
                rh.harvest_task([], task(scope=scope), proposer="a", created_at=T0)

    def test_forged_approved_dict_is_refused(self):
        c = learning()
        good = approved(c)
        for patch in ({"approver": "agent-dev"}, {"payload_hash": "0" * 64}, {"capability": "other"}, {"decided_at": None}):
            with self.assertRaises(bc.PromotionError, msg=str(patch)):
                promote(c, {**good, **patch})
        forged = {**good, "payload": {**good["payload"], "to_scope": "global"}}
        with self.assertRaises(bc.PromotionError):
            promote(c, forged)

    def test_ledger_and_now_are_required(self):
        c = learning()
        appr = approved(c)
        with self.assertRaises(TypeError):
            rh.promote(c, appr, to_scope="project", policy_version=POLICY, promoted_at=T2, now=T1)
        with self.assertRaises(TypeError):
            rh.promote(c, appr, to_scope="project", policy_version=POLICY, promoted_at=T2, ledger=LEDGERS[c["id"]])
        with self.assertRaises(bc.PromotionError):
            promote(c, appr, now=None)
        with self.assertRaises(bc.PromotionError):
            promote(c, appr, ledger=None)
        with self.assertRaises(bc.PromotionError):
            promote(c, appr, ledger=[])

    def test_same_title_different_content_gets_different_ids(self):
        t = task(learnings=[{"title": "Same", "content": "one"}, {"title": "Same", "content": "two"}])
        _, cands = rh.harvest_task([], t, proposer="a", created_at=T0)
        self.assertEqual(len({c["id"] for c in cands}), 2)
        self.assertNotEqual(rh._cid("a|b", "c"), rh._cid("a", "b|c"))

    def test_digest_ignores_evidence_order_and_whitespace(self):
        ev = [{"kind": "k", "ref": "a", "digest": bc.sha256_text("a")}, {"kind": "k", "ref": "b", "digest": bc.sha256_text("b")}]
        led, _ = rh.harvest_task([], task(evidence=ev), proposer="a", created_at=T0)
        spaced = task(evidence=ev[::-1], learnings=[{"title": " Pin  versions ", "content": "Pin tool\nversions in lockfiles."}])
        led2, new = rh.harvest_task(led, spaced, proposer="a", created_at=T1)
        self.assertEqual((new, led2), ([], led))

    def test_content_length_is_capped(self):
        long = "x" * (rh.MAX_CONTENT_CHARS + 1)
        led, _, _ = ingest([])
        with self.assertRaises(bc.PromotionError):
            rh.propose_pattern(led, source_id=SID, proposer="a", project_id="p", title="t", content=long,
                               sensitivity="internal", redaction_checked=True, consent="granted", created_at=T0)
        with self.assertRaises(bc.PromotionError):
            rh.harvest_task([], task(learnings=[{"title": "t", "content": long}]), proposer="a", created_at=T0)


class ExampleAndSchemaTests(unittest.TestCase):
    def test_example_is_sound(self):
        self.assertEqual([p for c in EXAMPLE["candidates"] for p in rh.validate_candidate(c)], [])
        self.assertTrue(all(c["review_status"] == "proposed" for c in EXAMPLE["candidates"]))

    def test_validate_candidate_flags_problems(self):
        c = copy.deepcopy(EXAMPLE["candidates"][0])
        c["content"] = "edited"
        self.assertTrue(rh.validate_candidate(c))
        c = copy.deepcopy(EXAMPLE["candidates"][1])
        c["review_status"] = "promoted"
        self.assertTrue(rh.validate_candidate(c))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_example_matches_schema_and_bad_data_fails(self):
        sch = json.loads((ROOT / "schemas/research-harvest.schema.json").read_text(encoding="utf-8"))
        jsonschema.validate(EXAMPLE, sch)
        bad = copy.deepcopy(EXAMPLE)
        bad["candidates"][1]["provenance"]["task_id"] = None
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, sch)
        bad = copy.deepcopy(EXAMPLE)
        bad["candidates"][1]["review_status"] = "promoted"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, sch)

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_promoted_output_matches_schema(self):
        c = learning()
        out = promote(c, approved(c))
        sch = json.loads((ROOT / "schemas/research-harvest.schema.json").read_text(encoding="utf-8"))
        jsonschema.validate({"schema_version": "1.0.0", "receipts": [], "candidates": [out]}, sch)


if __name__ == "__main__":
    unittest.main()
