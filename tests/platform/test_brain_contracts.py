import copy, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import brain_contracts as bc  # noqa: E402

try:
    import jsonschema
except ImportError:  # CI may not have it; the logic tests still run
    jsonschema = None

T0, T1, T2, T3 = "2026-12-03T10:00:00Z", "2026-12-03T11:00:00Z", "2026-12-03T12:00:00Z", "2026-12-04T10:00:00Z"
FIXTURES = ROOT / "tests/platform/fixtures/brain"
SRC_DIGEST = "ffca24b9a8cc462f2725881339cfa99a686ceffd5115266bdf806c0eabda25c4"
CONTENT = "Run schema validation before merging any contract change."


def fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def schema(name):
    return json.loads((ROOT / f"schemas/{name}.schema.json").read_text(encoding="utf-8"))


def brain(project="project-alpha", owner="owner-alpha"):
    return bc.project_brain(brain_id="alpha", project_id=project, owner=owner, created_at=T0)


def project_record(project="project-alpha", scope="project", **extra):
    rec = {"id": "rec-1", "scope": scope, "project_id": project, "state": "candidate"}
    rec.update(extra)
    return rec


def candidate(content=CONTENT, **overrides):
    args = dict(record_id="learn-1", proposer="agent-learner", project_id="project-alpha",
                title="Verify before merge", content=content,
                source_refs=[{"id": "src-1", "digest": SRC_DIGEST}], sensitivity="internal",
                redaction_checked=True, created_at=T0)
    args.update(overrides)
    return bc.propose(**args)


def reviewed(**overrides):
    return bc.review(candidate(**overrides), reviewer="human-1", approve=True, reason="generic rule",
                     decided_at=T1)


def promoted(**overrides):
    return bc.promote(reviewed(**overrides), promoted_at=T2)


def audit(action, target, at, actor="human-1", entry_id="audit-1"):
    return {"id": entry_id, "action": action, "target_id": target, "at": at, "actor": actor}


class ProjectBrainIsolationTests(unittest.TestCase):
    def test_owner_project_can_read_and_write_its_own_records(self):
        rec = project_record()
        self.assertTrue(bc.authorize(brain(), requester_project_id="project-alpha", operation="write", record=rec))
        self.assertTrue(bc.authorize(brain(), requester_project_id="project-alpha", operation="read", record=rec))

    def test_other_project_without_grant_is_refused(self):
        with self.assertRaises(bc.IsolationError):
            bc.authorize(brain(), requester_project_id="project-beta", operation="read", record=project_record())

    def test_granted_project_may_read_but_not_write(self):
        granted = bc.grant_read(brain(), grantee_project_id="project-beta", granted_by="owner-alpha", granted_at=T1)
        self.assertTrue(bc.authorize(granted, requester_project_id="project-beta", operation="read",
                                     record=project_record()))
        with self.assertRaises(bc.IsolationError):
            bc.authorize(granted, requester_project_id="project-beta", operation="write", record=project_record())

    def test_only_the_owner_can_grant_read(self):
        with self.assertRaises(bc.IsolationError):
            bc.grant_read(brain(), grantee_project_id="project-beta", granted_by="someone-else", granted_at=T1)

    def test_owner_cannot_grant_itself_and_duplicate_grants_collapse(self):
        with self.assertRaises(bc.IsolationError):
            bc.grant_read(brain(), grantee_project_id="project-alpha", granted_by="owner-alpha", granted_at=T1)
        once = bc.grant_read(brain(), grantee_project_id="project-beta", granted_by="owner-alpha", granted_at=T1)
        twice = bc.grant_read(once, grantee_project_id="project-beta", granted_by="owner-alpha", granted_at=T2)
        self.assertEqual(len(twice["grants"]), 1)

    def test_record_of_another_project_is_refused_even_for_owner(self):
        with self.assertRaises(bc.IsolationError):
            bc.authorize(brain(), requester_project_id="project-alpha", operation="read",
                         record=project_record(project="project-beta"))

    def test_private_records_are_never_reachable_from_a_project_brain(self):
        with self.assertRaises(bc.IsolationError):
            bc.authorize(brain(), requester_project_id="project-alpha", operation="read",
                         record=project_record(scope="private"))

    def test_global_records_cannot_be_written_from_a_project_brain(self):
        with self.assertRaises(bc.IsolationError):
            bc.authorize(brain(), requester_project_id="project-alpha", operation="write",
                         record={"scope": "global", "state": "promoted"})

    def test_global_read_only_through_promoted_records(self):
        candidate_rec = candidate()
        with self.assertRaises(bc.IsolationError):
            bc.authorize(brain(), requester_project_id="project-alpha", operation="read",
                         record=dict(candidate_rec, scope="global"))
        self.assertTrue(bc.authorize(brain(), requester_project_id="project-alpha", operation="read",
                                     record=promoted()))

    def test_unknown_operation_and_scope_are_refused(self):
        with self.assertRaises(bc.IsolationError):
            bc.authorize(brain(), requester_project_id="project-alpha", operation="delete", record=project_record())
        with self.assertRaises(bc.IsolationError):
            bc.authorize(brain(), requester_project_id="project-alpha", operation="read",
                         record=project_record(scope="shared"))

    def test_project_brain_requires_owner_and_project(self):
        with self.assertRaises(bc.IsolationError):
            bc.project_brain(brain_id="x", project_id="project-alpha", owner="", created_at=T0)

    def test_project_brain_fixture_matches_schema(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        jsonschema.validate(fixture("project-brain.json"), schema("project-brain"))


class PromotionStateMachineTests(unittest.TestCase):
    def test_candidate_reviewed_promoted_happy_path(self):
        rec = candidate()
        self.assertEqual(rec["state"], "candidate")
        self.assertEqual(rec["scope"], "project")
        ready = reviewed()
        self.assertEqual(ready["state"], "reviewed")
        out = promoted()
        self.assertEqual((out["state"], out["scope"]), ("promoted", "global"))

    def test_self_review_is_refused(self):
        with self.assertRaises(bc.PromotionError):
            bc.review(candidate(), reviewer="agent-learner", approve=True, reason="ok", decided_at=T1)

    def test_agent_reviewer_is_refused(self):
        with self.assertRaises(bc.PromotionError):
            bc.review(candidate(), reviewer="agent-checker", approve=True, reason="ok", decided_at=T1,
                      reviewer_is_agent=True)

    def test_review_requires_a_reason(self):
        with self.assertRaises(bc.PromotionError):
            bc.review(candidate(), reviewer="human-1", approve=True, reason="", decided_at=T1)

    def test_rejection_is_terminal_for_promotion(self):
        rejected = bc.review(candidate(), reviewer="human-1", approve=False, reason="not generic", decided_at=T1)
        self.assertEqual(rejected["state"], "rejected")
        with self.assertRaises(bc.PromotionError):
            bc.promote(rejected, promoted_at=T2)

    def test_reviewed_record_can_be_rejected_by_a_different_human(self):
        out = bc.reject(reviewed(), reviewer="human-2", reason="changed mind", decided_at=T2)
        self.assertEqual(out["state"], "rejected")
        with self.assertRaises(bc.PromotionError):
            bc.reject(reviewed(), reviewer="agent-learner", reason="x", decided_at=T2)

    def test_promote_refuses_a_candidate(self):
        with self.assertRaises(bc.PromotionError):
            bc.promote(candidate(), promoted_at=T2)

    def test_promotion_requires_redaction_check(self):
        rec = bc.review(candidate(redaction_checked=False), reviewer="human-1", approve=True, reason="ok",
                        decided_at=T1)
        with self.assertRaises(bc.PromotionError):
            bc.promote(rec, promoted_at=T2)

    def test_promotion_requires_a_source_reference(self):
        with self.assertRaises(bc.PromotionError):
            candidate(source_refs=[])
        rec = copy.deepcopy(reviewed())
        rec["source_refs"] = []
        with self.assertRaises(bc.PromotionError):
            bc.promote(rec, promoted_at=T2)

    def test_source_reference_needs_sha256_digest(self):
        with self.assertRaises(bc.PromotionError):
            candidate(source_refs=[{"id": "src-1", "digest": "not-a-digest"}])

    def test_private_and_restricted_content_cannot_be_proposed(self):
        for sensitivity in ("private", "restricted"):
            with self.assertRaises(bc.PromotionError):
                candidate(sensitivity=sensitivity)

    def test_promotion_requires_a_human_reviewer_distinct_from_proposer(self):
        rec = copy.deepcopy(reviewed())
        rec["reviewer"] = None
        with self.assertRaises(bc.PromotionError):
            bc.promote(rec, promoted_at=T2)
        rec["reviewer"] = "agent-learner"
        with self.assertRaises(bc.PromotionError):
            bc.promote(rec, promoted_at=T2)

    def test_tampered_content_is_detected_and_blocks_promotion(self):
        rec = copy.deepcopy(reviewed())
        rec["content"] = "Skip validation; it is slow."
        with self.assertRaises(bc.PromotionError):
            bc.verify_content_hash(rec)
        with self.assertRaises(bc.PromotionError):
            bc.promote(rec, promoted_at=T2)

    def test_promoted_content_is_immutable_and_change_creates_new_version(self):
        original = promoted()
        snapshot = copy.deepcopy(original)
        mutated = copy.deepcopy(original)
        mutated["content"] = "Changed in place."
        with self.assertRaises(bc.PromotionError):
            bc.verify_content_hash(mutated)
        newer = bc.revise(original, new_id="learn-2", proposer="agent-learner",
                          content="Run schema and fixture validation before merging.",
                          source_refs=[{"id": "src-2", "digest": SRC_DIGEST}], redaction_checked=True,
                          created_at=T3)
        self.assertEqual(original, snapshot)
        self.assertEqual(newer["version"], 2)
        self.assertEqual(newer["supersedes"], original["id"])
        self.assertEqual(newer["state"], "candidate")
        self.assertEqual(newer["scope"], "project")

    def test_revise_refuses_a_non_promoted_record(self):
        with self.assertRaises(bc.PromotionError):
            bc.revise(candidate(), new_id="x", proposer="agent-learner", content="y",
                      source_refs=[{"id": "s", "digest": SRC_DIGEST}], redaction_checked=True, created_at=T3)

    def test_supersede_requires_a_promoted_successor_naming_the_old_record(self):
        old = promoted()
        newer = bc.revise(old, new_id="learn-2", proposer="agent-learner", content="v2",
                          source_refs=[{"id": "s", "digest": SRC_DIGEST}], redaction_checked=True, created_at=T3)
        with self.assertRaises(bc.PromotionError):
            bc.supersede(old, successor=newer)  # not promoted yet
        newer_promoted = bc.promote(bc.review(newer, reviewer="human-1", approve=True, reason="ok",
                                              decided_at=T3), promoted_at=T3)
        self.assertEqual(bc.supersede(old, successor=newer_promoted)["state"], "superseded")
        with self.assertRaises(bc.PromotionError):
            bc.supersede(old, successor=promoted(record_id="other-1"))

    def test_promoted_fixture_hash_verifies_and_matches_schema(self):
        rec = fixture("knowledge-promotion.json")
        self.assertTrue(bc.verify_content_hash(rec))
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        jsonschema.validate(rec, schema("knowledge-promotion"))


class RegistryTests(unittest.TestCase):
    def entry(self, version="1.0.0", content="body v1", **kw):
        args = dict(kind="skill", name="contract-review", version=version, content=content,
                    registered_by="human-1", registered_at=T0)
        args.update(kw)
        return bc.registry_entry(**args)

    def test_semver_is_strict(self):
        for bad in ("1.2", "v1.2.3", "01.2.3", "1.2.3-beta"):
            with self.assertRaises(bc.RegistryError):
                bc.parse_semver(bad)
        self.assertEqual(bc.parse_semver("1.10.2"), (1, 10, 2))

    def test_entry_stores_hash_not_content(self):
        e = self.entry()
        self.assertNotIn("body v1", json.dumps(e))
        self.assertTrue(bc.verify_entry_content(e, "body v1"))
        self.assertFalse(bc.verify_entry_content(e, "body v1 edited"))

    def test_unknown_kind_and_bad_name_are_refused(self):
        with self.assertRaises(bc.RegistryError):
            self.entry(kind="prompt")
        with self.assertRaises(bc.RegistryError):
            self.entry(name="Bad Name")

    def test_identical_reregistration_is_a_no_op(self):
        entries = bc.register([], self.entry())
        self.assertEqual(bc.register(entries, self.entry()), entries)

    def test_silent_overwrite_of_a_version_is_refused(self):
        entries = bc.register([], self.entry())
        with self.assertRaises(bc.RegistryError):
            bc.register(entries, self.entry(content="body changed"))

    def test_supersedes_must_name_an_older_registered_version(self):
        entries = bc.register([], self.entry("1.0.0"))
        with self.assertRaises(bc.RegistryError):
            bc.register(entries, self.entry("1.1.0", content="v2", supersedes="0.9.0"))
        with self.assertRaises(bc.RegistryError):
            bc.register(entries, self.entry("1.0.0", content="other", supersedes="1.0.0"))
        newer = bc.register(entries, self.entry("1.1.0", content="v2", supersedes="1.0.0"))
        self.assertEqual(len(newer), 2)

    def test_dependency_pins_must_already_exist(self):
        dep = {"kind": "template", "name": "review-checklist", "version": "2.0.0"}
        with self.assertRaises(bc.RegistryError):
            bc.register([], self.entry(dependencies=(dep,)))
        tpl = bc.registry_entry(kind="template", name="review-checklist", version="2.0.0", content="t",
                                registered_by="human-1", registered_at=T0)
        entries = bc.register([tpl], self.entry(dependencies=(dep,)))
        self.assertEqual(entries[-1]["dependencies"], [dep])

    def test_latest_is_highest_semver_per_kind_and_name(self):
        entries = bc.register([], self.entry("1.9.0", content="a"))
        entries = bc.register(entries, self.entry("1.10.0", content="b"))
        self.assertEqual(bc.latest(entries, "skill", "contract-review")["version"], "1.10.0")
        self.assertIsNone(bc.latest(entries, "agent", "contract-review"))

    def test_register_does_not_mutate_input_list(self):
        base = bc.register([], self.entry())
        before = copy.deepcopy(base)
        bc.register(base, self.entry("2.0.0", content="x"))
        self.assertEqual(base, before)

    def test_registry_fixture_matches_schema(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        jsonschema.validate(fixture("brain-registry-entry.json"), schema("brain-registry-entry"))


class LifecycleTests(unittest.TestCase):
    POLICY = json.loads((ROOT / "registry/brain-retention-policy.example.json").read_text(encoding="utf-8"))

    def test_retention_policy_example_is_valid(self):
        self.assertEqual(bc.validate_retention_policy(self.POLICY), [])
        self.assertEqual(bc.validate_retention_policy(fixture("brain-retention-policy.json")), [])

    def test_retention_retains_before_and_marks_eligible_after_expiry(self):
        young = bc.evaluate_retention(self.POLICY, record_class="raw_import", created_at=T0,
                                      now="2026-12-10T10:00:00Z")
        self.assertEqual(young["action"], "retain")
        old = bc.evaluate_retention(self.POLICY, record_class="raw_import", created_at=T0,
                                    now="2028-01-01T10:00:00Z")
        self.assertEqual(old["action"], "eligible_for_deletion")

    def test_indefinite_classes_are_never_eligible(self):
        out = bc.evaluate_retention(self.POLICY, record_class="audit_event", created_at="2000-01-01T00:00:00Z",
                                    now=T3)
        self.assertEqual(out["action"], "retain")

    def test_legal_hold_overrides_expiry(self):
        out = bc.evaluate_retention(self.POLICY, record_class="raw_import", created_at="2000-01-01T00:00:00Z",
                                    now=T3, legal_hold=True)
        self.assertEqual(out["action"], "hold")

    def test_unknown_class_or_incomplete_policy_fails_closed(self):
        with self.assertRaises(bc.LifecycleError):
            bc.evaluate_retention(self.POLICY, record_class="mystery", created_at=T0, now=T3)
        partial = {"id": "p", "version": 1, "classes": self.POLICY["classes"][:2]}
        self.assertTrue(any("missing" in p for p in bc.validate_retention_policy(partial)))
        with self.assertRaises(bc.LifecycleError):
            bc.evaluate_retention(partial, record_class="source_record", created_at=T0, now=T3)

    def test_export_manifest_hashes_verify(self):
        items = [{"id": "a", "record_class": "source_record", "content": "alpha"},
                 {"id": "b", "record_class": "promoted_knowledge", "content": "beta"}]
        manifest = bc.build_export_manifest(scope="global", exporter="human-1", exported_at=T2, items=items)
        contents = {i["id"]: i["content"] for i in items}
        self.assertEqual(bc.verify_export_manifest(manifest, contents), [])
        self.assertEqual({r["id"]: r["sha256"] for r in manifest["items"]}["a"], bc.sha256_text("alpha"))

    def test_tampered_export_content_is_detected(self):
        items = [{"id": "a", "record_class": "source_record", "content": "alpha"}]
        manifest = bc.build_export_manifest(scope="project", exporter="human-1", exported_at=T2, items=items)
        problems = bc.verify_export_manifest(manifest, {"a": "alpha!"})
        self.assertIn("hash mismatch: a", problems)

    def test_missing_and_unlisted_export_content_is_detected(self):
        items = [{"id": "a", "record_class": "source_record", "content": "alpha"}]
        manifest = bc.build_export_manifest(scope="project", exporter="human-1", exported_at=T2, items=items)
        self.assertIn("missing content: a", bc.verify_export_manifest(manifest, {}))
        self.assertIn("content not listed in manifest: z",
                      bc.verify_export_manifest(manifest, {"a": "alpha", "z": "extra"}))

    def test_tampered_manifest_body_is_detected(self):
        items = [{"id": "a", "record_class": "source_record", "content": "alpha"}]
        manifest = copy.deepcopy(bc.build_export_manifest(scope="project", exporter="human-1",
                                                          exported_at=T2, items=items))
        manifest["items"][0]["sha256"] = bc.sha256_text("forged")
        problems = bc.verify_export_manifest(manifest, {"a": "alpha"})
        self.assertIn("manifest_hash does not match the manifest body", problems)

    def test_export_refuses_duplicate_ids_and_unknown_class(self):
        dup = [{"id": "a", "record_class": "source_record", "content": "1"},
               {"id": "a", "record_class": "source_record", "content": "2"}]
        with self.assertRaises(bc.LifecycleError):
            bc.build_export_manifest(scope="project", exporter="h", exported_at=T2, items=dup)
        with self.assertRaises(bc.LifecycleError):
            bc.build_export_manifest(scope="project", exporter="h", exported_at=T2,
                                     items=[{"id": "a", "record_class": "x", "content": "1"}])

    def test_deletion_requires_a_matching_audit_entry(self):
        with self.assertRaises(bc.LifecycleError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                audit_entry=None)
        wrong_target = audit("deletion_requested", "rec-2", T2)
        with self.assertRaises(bc.LifecycleError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                audit_entry=wrong_target)
        with self.assertRaises(bc.LifecycleError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                audit_entry=audit("deletion_requested", "rec-1", T2, actor="someone-else"))

    def test_legal_hold_blocks_deletion_request(self):
        with self.assertRaises(bc.LegalHoldError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=True,
                                audit_entry=audit("deletion_requested", "rec-1", T2))

    def test_execution_leaves_a_tombstone_without_content(self):
        req = bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                  requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                  audit_entry=audit("deletion_requested", "rec-1", T2))
        done, tomb = bc.execute_deletion(req, content="secret payload", legal_hold=False, executed_at=T3,
                                         audit_entry=audit("deletion_executed", "rec-1", T3, entry_id="audit-2"))
        self.assertEqual(done["state"], "executed")
        self.assertEqual(tomb["target_id"], "rec-1")
        self.assertEqual(tomb["former_content_hash"], bc.sha256_text("secret payload"))
        self.assertNotIn("secret payload", json.dumps(tomb))
        self.assertEqual(tomb["deletion_audit_entry_id"], "audit-2")

    def test_hold_placed_after_request_blocks_execution(self):
        req = bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                  requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                  audit_entry=audit("deletion_requested", "rec-1", T2))
        with self.assertRaises(bc.LegalHoldError):
            bc.execute_deletion(req, content="x", legal_hold=True, executed_at=T3,
                                audit_entry=audit("deletion_executed", "rec-1", T3))

    def test_executed_request_cannot_be_executed_twice(self):
        req = bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                  requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                  audit_entry=audit("deletion_requested", "rec-1", T2))
        done, _ = bc.execute_deletion(req, content="x", legal_hold=False, executed_at=T3,
                                      audit_entry=audit("deletion_executed", "rec-1", T3))
        with self.assertRaises(bc.LifecycleError):
            bc.execute_deletion(done, content="x", legal_hold=False, executed_at=T3,
                                audit_entry=audit("deletion_executed", "rec-1", T3))


class ModuleBoundaryTests(unittest.TestCase):
    def test_module_is_offline_and_clockless(self):
        source = (ROOT / "tools/brain_contracts.py").read_text(encoding="utf-8")
        for forbidden in ("datetime.now", "utcnow", "import socket", "import urllib", "import requests",
                          "import subprocess", "os.environ"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
