import ast, copy, json, sys, unittest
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
POLICY = json.loads((ROOT / "registry/brain-retention-policy.example.json").read_text(encoding="utf-8"))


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


def registered(kind, name, version, content, **kw):
    args = dict(kind=kind, name=name, version=version, content=content, registered_by="human-1", registered_at=T0)
    args.update(kw)
    return bc.registry_entry(**args)


def successor(old, version, record_id="learn-2"):
    """A candidate that names old as its supersedes link, promoted with the given version."""
    cand = bc.propose(record_id=record_id, proposer="agent-learner", project_id=old["project_id"], title="v",
                      content="successor content", source_refs=[{"id": "s", "digest": SRC_DIGEST}],
                      sensitivity="internal", redaction_checked=True, created_at=T3,
                      supersedes=old["id"], version=version)
    return bc.promote(bc.review(cand, reviewer="human-1", approve=True, reason="ok", decided_at=T3),
                      promoted_at=T3)


def forbidden_constructs(source):
    """AST check: network/process imports, environment access, dynamic import and clock reads."""
    banned_modules = {"socket", "http", "urllib", "requests", "subprocess", "importlib"}
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [a.name for a in node.names if a.name.split(".")[0] in banned_modules]
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] in banned_modules:
                found.append(node.module)
            found += [a.name for a in node.names if a.name == "environ"]
        elif isinstance(node, ast.Attribute) and (node.attr in ("environ", "now", "utcnow", "today")):
            found.append(node.attr)
        elif isinstance(node, ast.Name) and node.id == "__import__":
            found.append("__import__")
    return found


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
        self.assertEqual(reviewed()["state"], "reviewed")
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
        self.assertEqual(bc.reject(reviewed(), reviewer="human-2", reason="changed mind",
                                   decided_at=T2)["state"], "rejected")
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
        self.assertEqual((newer["version"], newer["supersedes"], newer["state"], newer["scope"]),
                         (2, original["id"], "candidate", "project"))

    def test_revise_refuses_a_non_promoted_record(self):
        with self.assertRaises(bc.PromotionError):
            bc.revise(candidate(), new_id="x", proposer="agent-learner", content="y",
                      source_refs=[{"id": "s", "digest": SRC_DIGEST}], redaction_checked=True, created_at=T3)

    def test_supersede_requires_a_promoted_successor_naming_the_old_record(self):
        old = promoted()
        unpromoted = bc.propose(record_id="learn-2", proposer="agent-learner", project_id="project-alpha",
                                title="v2", content="v2", source_refs=[{"id": "s", "digest": SRC_DIGEST}],
                                sensitivity="internal", redaction_checked=True, created_at=T3,
                                supersedes=old["id"], version=2)
        with self.assertRaises(bc.PromotionError):
            bc.supersede(old, successor=unpromoted)
        self.assertEqual(bc.supersede(old, successor=successor(old, 2))["state"], "superseded")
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
        return registered("skill", "contract-review", version, content, **kw)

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
            registered("prompt", "x-skill", "1.0.0", "c")
        with self.assertRaises(bc.RegistryError):
            registered("skill", "Bad Name", "1.0.0", "c")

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
        self.assertEqual(len(bc.register(entries, self.entry("1.1.0", content="v2", supersedes="1.0.0"))), 2)

    def test_dependency_pins_must_already_exist(self):
        dep = {"kind": "template", "name": "review-checklist", "version": "2.0.0"}
        with self.assertRaises(bc.RegistryError):
            bc.register([], self.entry(dependencies=(dep,)))
        tpl = registered("template", "review-checklist", "2.0.0", "t")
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


class RegistryFixTests(unittest.TestCase):
    def test_trailing_newline_cannot_create_a_shadow_version(self):
        entries = bc.register([], registered("skill", "x-skill", "1.2.3", "A"))
        with self.assertRaises(bc.RegistryError):
            bc.register(entries, registered("skill", "x-skill", "1.2.3\n", "B"))

    def test_trailing_newline_is_rejected_in_names_and_versions(self):
        for kind, name, version in (("skill", "x-skill\n", "1.0.0"), ("skill", "x-skill", "1.0.0\n")):
            with self.assertRaises(bc.RegistryError):
                registered(kind, name, version, "c")
        with self.assertRaises(bc.RegistryError):
            registered("skill", "x-skill", "1.0.1", "c", supersedes="1.0.0\n")

    def test_identical_hash_with_different_dependencies_is_a_conflict(self):
        tpl = registered("template", "review-checklist", "2.0.0", "t")
        base = registered("skill", "contract-review", "1.0.0", "A")
        entries = bc.register(bc.register([], tpl), base)
        dep = {"kind": "template", "name": "review-checklist", "version": "2.0.0"}
        with self.assertRaises(bc.RegistryError):
            bc.register(entries, registered("skill", "contract-review", "1.0.0", "A", dependencies=(dep,)))

    def test_identical_hash_with_different_metadata_is_a_conflict(self):
        entries = bc.register([], registered("skill", "contract-review", "1.0.0", "A"))
        with self.assertRaises(bc.RegistryError):
            bc.register(entries, registered("skill", "contract-review", "1.0.0", "A", registered_by="human-2"))


class GlobalSensitivityTests(unittest.TestCase):
    def test_restricted_or_private_global_record_is_denied(self):
        for sensitivity in ("restricted", "private"):
            with self.assertRaises(bc.IsolationError):
                bc.authorize_global_read(dict(promoted(), sensitivity=sensitivity))

    def test_promote_refuses_restricted_sensitivity(self):
        cand = dict(candidate(), sensitivity="restricted")
        rv = bc.review(cand, reviewer="human-1", approve=True, reason="ok", decided_at=T1)
        with self.assertRaises(bc.PromotionError):
            bc.promote(rv, promoted_at=T2)


class IdentityTests(unittest.TestCase):
    def test_none_or_blank_grantee_is_refused(self):
        for bad in (None, "", "   "):
            with self.assertRaises(bc.IsolationError):
                bc.grant_read(brain(), grantee_project_id=bad, granted_by="owner-alpha", granted_at=T1)

    def test_none_or_blank_requester_is_denied_even_with_a_matching_grant(self):
        for bad in (None, "", "   "):
            poisoned = dict(brain(), grants=[{"grantee_project_id": bad, "access": "read",
                                              "granted_by": "owner-alpha", "granted_at": T1}])
            with self.assertRaises(bc.IsolationError):
                bc.authorize(poisoned, requester_project_id=bad, operation="read", record=project_record())

    def test_identity_variants_cannot_self_review(self):
        for variant in ("Alice", "alice ", " ALICE", "ａlice"):
            with self.assertRaises(bc.PromotionError):
                bc.review(candidate(proposer="alice"), reviewer=variant, approve=True, reason="ok", decided_at=T1)

    def test_identity_variants_cannot_self_reject_or_self_promote(self):
        rv = bc.review(candidate(proposer="alice"), reviewer="bob", approve=True, reason="ok", decided_at=T1)
        with self.assertRaises(bc.PromotionError):
            bc.reject(rv, reviewer="Alice ", reason="no", decided_at=T2)
        rv["reviewer"] = "ALICE "
        with self.assertRaises(bc.PromotionError):
            bc.promote(rv, promoted_at=T2)

    def test_blank_identities_are_refused(self):
        with self.assertRaises(bc.PromotionError):
            candidate(proposer="   ")
        with self.assertRaises(bc.PromotionError):
            bc.review(candidate(), reviewer="", approve=True, reason="ok", decided_at=T1)


class ReviewFixTests(unittest.TestCase):
    def test_reject_refuses_tampered_content(self):
        rv = bc.review(candidate(), reviewer="human-1", approve=True, reason="ok", decided_at=T1)
        rv["content"] = "Skip validation."
        with self.assertRaises(bc.PromotionError):
            bc.reject(rv, reviewer="human-2", reason="no", decided_at=T2)


class LifecycleTests(unittest.TestCase):
    def test_retention_policy_example_is_valid(self):
        self.assertEqual(bc.validate_retention_policy(POLICY), [])
        self.assertEqual(bc.validate_retention_policy(fixture("brain-retention-policy.json")), [])

    def test_retention_retains_before_and_marks_eligible_after_expiry(self):
        self.assertEqual(bc.evaluate_retention(POLICY, record_class="raw_import", created_at=T0,
                                               now="2026-12-10T10:00:00Z")["action"], "retain")
        self.assertEqual(bc.evaluate_retention(POLICY, record_class="raw_import", created_at=T0,
                                               now="2028-01-01T10:00:00Z")["action"], "eligible_for_deletion")

    def test_indefinite_classes_are_never_eligible(self):
        out = bc.evaluate_retention(POLICY, record_class="audit_event", created_at="2000-01-01T00:00:00Z", now=T3)
        self.assertEqual(out["action"], "retain")

    def test_legal_hold_overrides_expiry(self):
        out = bc.evaluate_retention(POLICY, record_class="raw_import", created_at="2000-01-01T00:00:00Z",
                                    now=T3, legal_hold=True)
        self.assertEqual(out["action"], "hold")

    def test_unknown_class_or_incomplete_policy_fails_closed(self):
        with self.assertRaises(bc.LifecycleError):
            bc.evaluate_retention(POLICY, record_class="mystery", created_at=T0, now=T3)
        partial = {"id": "p", "version": 1, "classes": POLICY["classes"][:2]}
        self.assertTrue(any("missing" in p for p in bc.validate_retention_policy(partial)))
        with self.assertRaises(bc.LifecycleError):
            bc.evaluate_retention(partial, record_class="source_record", created_at=T0, now=T3)

    def test_naive_and_aware_timestamps_raise_module_error(self):
        with self.assertRaises(bc.LifecycleError):
            bc.evaluate_retention(POLICY, record_class="raw_import", created_at="2026-12-03T10:00:00", now=T3)
        with self.assertRaises(bc.LifecycleError):
            bc.evaluate_retention(POLICY, record_class="raw_import", created_at=T0, now="not-a-time")

    def test_audit_and_promoted_knowledge_must_never_expire(self):
        for cls in ("audit_event", "promoted_knowledge"):
            policy = copy.deepcopy(POLICY)
            next(c for c in policy["classes"] if c["record_class"] == cls)["retention_days"] = 365
            self.assertTrue(any(cls in p for p in bc.validate_retention_policy(policy)), cls)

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
        self.assertIn("hash mismatch: a", bc.verify_export_manifest(manifest, {"a": "alpha!"}))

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
        self.assertIn("manifest_hash does not match the manifest body",
                      bc.verify_export_manifest(manifest, {"a": "alpha"}))

    def test_export_refuses_duplicate_ids_and_unknown_class(self):
        dup = [{"id": "a", "record_class": "source_record", "content": "1"},
               {"id": "a", "record_class": "source_record", "content": "2"}]
        with self.assertRaises(bc.LifecycleError):
            bc.build_export_manifest(scope="project", exporter="h", exported_at=T2, items=dup)
        with self.assertRaises(bc.LifecycleError):
            bc.build_export_manifest(scope="project", exporter="h", exported_at=T2,
                                     items=[{"id": "a", "record_class": "x", "content": "1"}])

    def test_forged_manifest_with_duplicate_row_is_detected(self):
        items = [{"id": "a", "record_class": "source_record", "content": "alpha"}]
        forged = copy.deepcopy(bc.build_export_manifest(scope="project", exporter="h", exported_at=T2, items=items))
        forged["items"].append(copy.deepcopy(forged["items"][0]))
        body = {k: v for k, v in forged.items() if k != "manifest_hash"}
        forged["manifest_hash"] = bc.sha256_text(bc.canonical(body))
        problems = bc.verify_export_manifest(forged, {"a": "alpha"})
        self.assertTrue(any("duplicate" in p for p in problems), problems)

    def test_dropped_row_is_detected_even_with_recomputed_hash(self):
        items = [{"id": "a", "record_class": "source_record", "content": "alpha"},
                 {"id": "b", "record_class": "source_record", "content": "beta"}]
        forged = copy.deepcopy(bc.build_export_manifest(scope="project", exporter="h", exported_at=T2, items=items))
        forged["items"] = forged["items"][:1]
        body = {k: v for k, v in forged.items() if k != "manifest_hash"}
        forged["manifest_hash"] = bc.sha256_text(bc.canonical(body))
        problems = bc.verify_export_manifest(forged, {"a": "alpha"})
        self.assertTrue(problems, "dropping a row and its content must not verify")

    def test_deletion_requires_a_matching_audit_entry(self):
        with self.assertRaises(bc.LifecycleError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                audit_entry=None)
        with self.assertRaises(bc.LifecycleError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                audit_entry=audit("deletion_requested", "rec-2", T2))
        with self.assertRaises(bc.LifecycleError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                audit_entry=audit("deletion_requested", "rec-1", T2, actor="someone-else"))

    def test_legal_hold_blocks_deletion_request(self):
        with self.assertRaises(bc.LegalHoldError):
            bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                requester="human-1", reason="user request", requested_at=T2, legal_hold=True,
                                audit_entry=audit("deletion_requested", "rec-1", T2))

    def _request(self):
        return bc.request_deletion(request_id="del-1", record_id="rec-1", record_class="raw_import",
                                   requester="human-1", reason="user request", requested_at=T2, legal_hold=False,
                                   audit_entry=audit("deletion_requested", "rec-1", T2))

    def test_execution_leaves_a_tombstone_without_content_and_records_executor(self):
        done, tomb = bc.execute_deletion(self._request(), content="secret payload", legal_hold=False,
                                         executed_at=T3, executor="ops-1",
                                         audit_entry=audit("deletion_executed", "rec-1", T3, entry_id="audit-2"))
        self.assertEqual(done["state"], "executed")
        self.assertEqual(tomb["target_id"], "rec-1")
        self.assertEqual(tomb["former_content_hash"], bc.sha256_text("secret payload"))
        self.assertEqual(tomb["executor"], "ops-1")
        self.assertNotIn("secret payload", json.dumps(tomb))
        self.assertEqual(tomb["deletion_audit_entry_id"], "audit-2")

    def test_empty_executor_is_refused(self):
        for bad in ("", "   ", None):
            with self.assertRaises(bc.LifecycleError):
                bc.execute_deletion(self._request(), content="x", legal_hold=False, executed_at=T3,
                                    executor=bad, audit_entry=audit("deletion_executed", "rec-1", T3))

    def test_hold_placed_after_request_blocks_execution(self):
        with self.assertRaises(bc.LegalHoldError):
            bc.execute_deletion(self._request(), content="x", legal_hold=True, executed_at=T3, executor="ops-1",
                                audit_entry=audit("deletion_executed", "rec-1", T3))

    def test_executed_request_cannot_be_executed_twice(self):
        done, _ = bc.execute_deletion(self._request(), content="x", legal_hold=False, executed_at=T3,
                                      executor="ops-1", audit_entry=audit("deletion_executed", "rec-1", T3))
        with self.assertRaises(bc.LifecycleError):
            bc.execute_deletion(done, content="x", legal_hold=False, executed_at=T3, executor="ops-1",
                                audit_entry=audit("deletion_executed", "rec-1", T3))


class SupersedeFixTests(unittest.TestCase):
    def test_successor_version_must_be_greater_than_old(self):
        old = promoted()
        with self.assertRaises(bc.PromotionError):
            bc.supersede(old, successor=successor(old, 1))

    def test_tampered_old_content_blocks_supersede(self):
        old = promoted()
        newer = successor(old, 2)
        old["content"] = "altered"
        with self.assertRaises(bc.PromotionError):
            bc.supersede(old, successor=newer)

    def test_tampered_successor_blocks_supersede(self):
        old = promoted()
        newer = successor(old, 2)
        newer["content"] = "altered"
        with self.assertRaises(bc.PromotionError):
            bc.supersede(old, successor=newer)


class ModuleBoundaryTests(unittest.TestCase):
    def test_module_source_has_no_forbidden_constructs(self):
        source = (ROOT / "tools/brain_contracts.py").read_text(encoding="utf-8")
        self.assertEqual(forbidden_constructs(source), [])

    def test_boundary_checker_flags_each_forbidden_construct(self):
        cases = ["import socket", "import http.client", "from urllib import request", "import requests",
                 "import subprocess", "import os\nos.environ['X']", "from os import environ",
                 "__import__('os')", "from datetime import datetime\ndatetime.now()", "import importlib"]
        for source in cases:
            self.assertTrue(forbidden_constructs(source), source)
        self.assertEqual(forbidden_constructs("import json\nimport hashlib"), [])


if __name__ == "__main__":
    unittest.main()
