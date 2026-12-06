import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import agent_profile_registry as apr  # noqa: E402
import platform_policy as pp  # noqa: E402
import prompt_pattern_registry as ppr  # noqa: E402

try:
    import jsonschema
except ImportError:  # CI may not have it; the logic tests still run
    jsonschema = None


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


PROFILES = load("registry/agent-profiles.example.json")
PATTERNS = load("registry/prompt-patterns.example.json")
SOURCES = load("registry/agent-research-sources.json")
AGENTS_INDEX = load("registry/agents.json")
POLICIES = load("registry/autonomy-policies.example.json")
SELF = "tests/platform/test_w2_w3_agent_profiles_prompt_registry.py"


def profile(agent_id):
    return copy.deepcopy(next(p for p in PROFILES["profiles"] if p["agent_id"] == agent_id))


def definition_of(entry):
    return load(entry["definition_ref"])


def registry_with(entry, definition=None):
    """Registry containing one modified entry; the definition may be replaced and is re-hashed unless told otherwise."""
    reg = {**PROFILES, "profiles": [entry]}
    defs = {entry["definition_ref"]: definition} if definition is not None else None
    return reg, defs


def errors_for(entry, definition=None):
    reg, defs = registry_with(entry, definition)
    return apr.check_profile_registry(reg, definitions=defs)


class ProfileRegistryTests(unittest.TestCase):
    def test_example_registry_is_valid_and_covers_every_indexed_definition(self):
        self.assertEqual(apr.check_profile_registry(PROFILES), [])
        self.assertEqual({p["agent_id"] for p in PROFILES["profiles"]}, {p["id"] for p in AGENTS_INDEX["profiles"]})

    def test_baseline_single_entry_is_valid(self):
        self.assertEqual(errors_for(profile("implementation-worker")), [])

    def test_schema_accepts_example_and_rejects_provider_fields(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        schema = load("schemas/agent-profile-registry.schema.json")
        jsonschema.validate(PROFILES, schema)
        bad = copy.deepcopy(PROFILES)
        bad["profiles"][0]["model_route"] = "balanced"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema)
        bad = copy.deepcopy(PROFILES)
        bad["profiles"][0]["policy"]["capability_ceiling"]["made.up"] = "allow"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema)

    def test_referenced_definitions_validate_against_the_existing_definition_schema(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        schema = load("schemas/agent-definition.schema.json")
        for entry in PROFILES["profiles"]:
            jsonschema.validate(definition_of(entry), schema)

    def test_definition_change_without_rehash_is_detected(self):
        entry = profile("independent-reviewer")
        definition = definition_of(entry)
        definition["summary"] = definition["summary"] + " Changed."
        self.assertTrue(any("definition_sha256" in e for e in errors_for(entry, definition)))
        entry["definition_sha256"] = apr.definition_digest(definition)
        self.assertEqual(errors_for(entry, definition), [])

    def test_role_and_identity_must_match_the_definition(self):
        entry = profile("independent-reviewer")
        entry["role"] = "implementer"
        self.assertTrue(any("role differs" in e for e in errors_for(entry)))
        entry = profile("independent-reviewer")
        entry["version"] = "2.0.0"
        self.assertTrue(any("definition id/version" in e for e in errors_for(entry)))

    def test_provider_or_model_names_are_rejected_in_identity(self):
        entry = profile("independent-reviewer")
        entry["agent_id"] = "claude-reviewer"
        self.assertTrue(any("names a provider" in e for e in errors_for(entry)))

    def test_provider_and_model_selection_fields_are_rejected(self):
        for field in ("model_route", "model", "provider", "providers"):
            entry = profile("independent-reviewer")
            entry[field] = "x"
            self.assertTrue(any("unknown fields" in e for e in errors_for(entry)), field)

    def test_unknown_provider_in_definition_is_rejected(self):
        entry = profile("independent-reviewer")
        definition = definition_of(entry)
        definition["runtime"]["providers"].append("some-new-cli")
        entry["definition_sha256"] = apr.definition_digest(definition)
        self.assertTrue(any("unknown provider" in e for e in errors_for(entry, definition)))

    def test_ceiling_cannot_exceed_definition_permissions(self):
        cases = {
            "repository.write": "independent-reviewer",       # read_only filesystem
            "git.branch.create": "independent-reviewer",      # read_only git
            "git.push": "implementation-worker",               # push false
            "pull_request.merge": "implementation-worker",     # merge false
            "secrets.request_scoped": "implementation-worker",  # no secret access
            "deployment.staging": "implementation-worker",     # external_actions none
            "agent.dispatch": "implementation-worker",         # only a coordinator dispatches
        }
        for cap, agent in cases.items():
            entry = profile(agent)
            entry["policy"]["capability_ceiling"][cap] = "approval"
            self.assertTrue(any(cap in e for e in errors_for(entry)), f"{cap} on {agent} was accepted")

    def test_external_actions_requiring_approval_can_be_approval_but_never_allow(self):
        entry = profile("implementation-worker")
        definition = definition_of(entry)
        definition["permissions"]["external_actions"] = "approval_required"
        entry["definition_sha256"] = apr.definition_digest(definition)
        entry["policy"]["capability_ceiling"]["deployment.staging"] = "approval"
        self.assertEqual([e for e in errors_for(entry, definition) if "deployment.staging" in e], [])
        entry["policy"]["capability_ceiling"]["deployment.staging"] = "allow"
        self.assertTrue(any("deployment.staging" in e for e in errors_for(entry, definition)))

    def test_policy_changes_budget_and_production_are_never_grantable(self):
        for cap in ("policy.modify", "budget.increase", "deployment.production"):
            entry = profile("engineering-coordinator")
            entry["policy"]["capability_ceiling"][cap] = "allow"
            self.assertTrue(any(cap in e for e in errors_for(entry)), cap)

    def test_unknown_capability_and_decision_are_rejected(self):
        entry = profile("engineering-coordinator")
        entry["policy"]["capability_ceiling"]["made.up"] = "allow"
        self.assertTrue(any("unknown capability" in e for e in errors_for(entry)))
        entry = profile("engineering-coordinator")
        entry["policy"]["capability_ceiling"]["repository.read"] = "yes"
        self.assertTrue(any("decision must be" in e for e in errors_for(entry)))

    def test_policy_block_may_only_hold_the_ceiling(self):
        entry = profile("engineering-coordinator")
        entry["policy"]["model"] = "x"
        self.assertTrue(any("policy must be exactly" in e for e in errors_for(entry)))

    def test_versioning_rules(self):
        base = profile("independent-reviewer")
        newer = copy.deepcopy(base)
        newer["version"] = "1.1.0"
        newer["supersedes"] = "1.0.0"
        definition = definition_of(base)
        definition["version"] = "1.1.0"
        newer["definition_sha256"] = apr.definition_digest(definition)
        defs = {base["definition_ref"]: definition}
        reg = {**PROFILES, "profiles": [newer]}
        self.assertTrue(any("supersedes unknown" in e for e in apr.check_profile_registry(reg, definitions=defs)))
        # Two active versions of one agent.
        base_def = definition_of(base)
        two = {**PROFILES, "profiles": [base, newer]}
        # The definition file is shared in this test, so check only the version rules.
        problems = [e for e in apr.check_profile_registry(two, definitions=defs) if "active" in e]
        self.assertTrue(any("more than one active" in e for e in problems))
        newer["status"] = "draft"
        problems = apr.check_profile_registry({**PROFILES, "profiles": [base, newer]}, definitions=defs)
        self.assertFalse(any("more than one active" in e for e in problems))
        # Superseding a newer or equal version is refused.
        newer["supersedes"] = "1.1.0"
        problems = apr.check_profile_registry({**PROFILES, "profiles": [base, newer]}, definitions=defs)
        self.assertTrue(any("not older" in e for e in problems))
        # Duplicate agent_id and version.
        dup = {**PROFILES, "profiles": [base, copy.deepcopy(base)]}
        self.assertTrue(any("duplicate" in e for e in apr.check_profile_registry(dup)))
        self.assertEqual(base_def["version"], "1.0.0")

    def test_definition_ref_must_stay_inside_the_repository(self):
        for ref in ("/etc/passwd", "../outside.json", "packs/../../x.json"):
            entry = profile("independent-reviewer")
            entry["definition_ref"] = ref
            self.assertTrue(any("relative path" in e for e in errors_for(entry)), ref)

    def test_missing_definition_file_is_an_error(self):
        entry = profile("independent-reviewer")
        entry["definition_ref"] = "packs/agent-intelligence/agents/does-not-exist.json"
        self.assertTrue(any("cannot read definition" in e for e in errors_for(entry)))


class EffectiveDecisionTests(unittest.TestCase):
    ORG, PROJECT = POLICIES

    def test_ceiling_narrows_a_permissive_chain(self):
        entry = profile("independent-reviewer")
        chain = [self.ORG, self.PROJECT]
        self.assertEqual(pp.evaluate(chain, "repository.write")["decision"], "allow")
        self.assertEqual(apr.effective_decision(entry, chain, "repository.write")["decision"], "deny")

    def test_ceiling_never_widens_a_denying_chain(self):
        entry = profile("implementation-worker")
        entry["policy"]["capability_ceiling"]["repository.write"] = "allow"
        denying = {"id": "t", "version": 1, "scope": "task", "capabilities": {"repository.write": "deny"}}
        out = apr.effective_decision(entry, [self.ORG, self.PROJECT, denying], "repository.write")
        self.assertEqual((out["chain_decision"], out["decision"]), ("deny", "deny"))

    def test_both_permitting_gives_the_more_restrictive_of_the_two(self):
        entry = profile("implementation-worker")
        chain = [self.ORG, self.PROJECT]
        self.assertEqual(apr.effective_decision(entry, chain, "repository.write")["decision"], "allow")
        entry["policy"]["capability_ceiling"]["repository.write"] = "approval"
        self.assertEqual(apr.effective_decision(entry, chain, "repository.write")["decision"], "approval")

    def test_unlisted_capability_is_denied(self):
        entry = profile("implementation-worker")
        entry["policy"]["capability_ceiling"].pop("repository.read")
        self.assertEqual(apr.effective_decision(entry, [self.ORG, self.PROJECT], "repository.read")["decision"], "deny")

    def test_active_profile_lookup(self):
        self.assertEqual(apr.active_profile(PROFILES, "test-verifier")["agent_id"], "test-verifier")
        self.assertIsNone(apr.active_profile(PROFILES, "nobody"))


def human_approved(pattern_id="scope-before-edit"):
    """Synthetic approved record for tests only. It is not shipped as registry data."""
    p = copy.deepcopy(next(x for x in PATTERNS["patterns"] if x["pattern_id"] == pattern_id))
    p["review"].update(state="approved", reviewed_at="2026-12-06", security_review="passed", fixture_ref=SELF,
                       approved_by="human:synthetic-approver", approved_body_sha256=p["body_sha256"])
    return p


def derived_approvable():
    p = human_approved()
    p["provenance"] = {"origin": "derived", "source_id": "x1xhlol-system-prompts-and-models", "source_revision": "rev-1",
                       "artifact_path": None, "artifact_sha256": "a" * 64, "captured_at": "2026-12-06", "analyst": "analyst-one"}
    p["license"] = {"status": "verified", "identifier": "MIT", "reuse": "adapt"}
    return p


def pattern_errors(pattern, sources=SOURCES):
    return ppr.check_pattern_registry({**PATTERNS, "patterns": [pattern]}, sources=sources)


def has(errors, text):
    return any(text in e for e in errors)


class PatternRegistryTests(unittest.TestCase):
    def test_example_registry_is_valid_and_ships_no_approval(self):
        self.assertEqual(ppr.check_pattern_registry(PATTERNS, sources=SOURCES), [])
        self.assertNotIn("approved", {p["review"]["state"] for p in PATTERNS["patterns"]})

    def test_example_derived_pattern_is_unreviewed_with_unknown_license(self):
        derived = [p for p in PATTERNS["patterns"] if p["provenance"]["origin"] == "derived"]
        self.assertTrue(derived)
        for p in derived:
            self.assertEqual(p["license"]["status"], "unknown")
            self.assertEqual(p["review"]["state"], "proposed")

    def test_schema_accepts_example_and_rejects_bad_shapes(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        schema = load("schemas/prompt-pattern-registry.schema.json")
        jsonschema.validate(PATTERNS, schema)
        jsonschema.validate({**PATTERNS, "patterns": [human_approved()]}, schema)
        for mutate in (lambda p: p.update(body="x" * 2001), lambda p: p["review"].update(state="done"),
                       lambda p: p.update(provider_scope=["some-new-cli"]), lambda p: p.update(extra=1)):
            bad = copy.deepcopy(PATTERNS)
            mutate(bad["patterns"][0])
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(bad, schema)

    def test_synthetic_approved_pattern_is_valid(self):
        self.assertEqual(pattern_errors(human_approved()), [])
        self.assertEqual(pattern_errors(derived_approvable()), [])

    def test_body_hash_must_match(self):
        p = copy.deepcopy(PATTERNS["patterns"][0])
        p["body"] += " Extra."
        self.assertTrue(has(pattern_errors(p), "body_sha256 does not match"))

    def test_approval_is_bound_to_the_exact_body(self):
        p = human_approved()
        p["body"] += " Extra."
        p["body_sha256"] = ppr.body_digest(p["body"])
        self.assertTrue(has(pattern_errors(p), "not bound to the current body hash"))

    def test_approval_needs_a_named_human_who_is_not_the_analyst(self):
        for value in (None, "", "agent:researcher", "maintainer", "human:"):
            p = human_approved()
            p["review"]["approved_by"] = value
            self.assertTrue(has(pattern_errors(p), "human:<name>"), value)
        p = human_approved()
        p["review"]["approved_by"] = "human:" + p["provenance"]["analyst"]
        self.assertTrue(has(pattern_errors(p), "cannot approve their own"))

    def test_approval_needs_security_review_fixture_and_review_date(self):
        for field, value, text in (("security_review", "not_done", "security_review passed"),
                                   ("security_review", "failed", "security_review passed"),
                                   ("reviewed_at", None, "reviewed_at"),
                                   ("fixture_ref", None, "fixture_ref"),
                                   ("fixture_ref", "tests/platform/no-such-fixture.json", "fixture_ref"),
                                   ("fixture_ref", "../outside", "fixture_ref"),
                                   ("owner", "", "owner")):
            p = human_approved()
            p["review"][field] = value
            self.assertTrue(has(pattern_errors(p), text), f"{field}={value}")

    def test_reviewed_state_also_needs_security_review_and_license(self):
        p = copy.deepcopy(next(x for x in PATTERNS["patterns"] if x["review"]["state"] == "reviewed"))
        self.assertEqual(pattern_errors(p), [])
        p["review"]["security_review"] = "not_done"
        self.assertTrue(has(pattern_errors(p), "security_review passed"))

    def test_unknown_or_restricted_license_blocks_review_and_approval(self):
        for status in ("unknown", "restricted"):
            p = derived_approvable()
            p["license"]["status"] = status
            self.assertTrue(has(pattern_errors(p), f"license status is {status}"), status)

    def test_derived_pattern_needs_adapt_rights_to_be_approved(self):
        p = derived_approvable()
        p["license"]["reuse"] = "reference_only"
        self.assertTrue(has(pattern_errors(p), "license.reuse adapt"))

    def test_derived_pattern_needs_a_known_source_and_revision(self):
        p = derived_approvable()
        p["provenance"]["source_id"] = "not-in-registry"
        self.assertTrue(has(pattern_errors(p), "not in the research source registry"))
        self.assertTrue(has(pattern_errors(p, sources=None), "sources=None"))
        self.assertEqual(pattern_errors(human_approved(), sources=None), [])
        for field in ("source_id", "source_revision", "artifact_sha256"):
            p = derived_approvable()
            p["provenance"][field] = None
            self.assertTrue(has(pattern_errors(p), field), field)

    def test_license_status_must_match_origin(self):
        p = derived_approvable()
        p["license"] = {"status": "independent", "identifier": None, "reuse": "adapt"}
        self.assertTrue(has(pattern_errors(p), "only valid for independently authored"))
        p = human_approved()
        p["license"]["status"] = "unknown"
        self.assertTrue(has(pattern_errors(p), "must have license status independent"))
        p = derived_approvable()
        p["license"]["identifier"] = None
        self.assertTrue(has(pattern_errors(p), "license.identifier"))

    def test_neutral_pattern_rejects_provider_names_and_commands(self):
        for text in ("Ask Claude to review the diff.", "Use the Codex CLI.", "Run `make test` first.", "Pass --force to it."):
            p = human_approved()
            p["body"] = text
            p["body_sha256"] = p["review"]["approved_body_sha256"] = ppr.body_digest(text)
            self.assertTrue(has(pattern_errors(p), "neutral") or has(pattern_errors(p), "provider"), text)
        p = human_approved()
        p["title"] = "Gemini style review"
        self.assertTrue(has(pattern_errors(p), "names a provider"))

    def test_provider_specific_pattern_may_name_its_provider_but_only_known_ones(self):
        p = human_approved()
        p["body"] = "In Claude Code, keep the instruction file short."
        p["body_sha256"] = p["review"]["approved_body_sha256"] = ppr.body_digest(p["body"])
        p["provider_scope"] = ["claude"]
        self.assertEqual(pattern_errors(p), [])
        for bad in ([], ["some-new-cli"], ["claude", "claude"], "claude", None):
            p["provider_scope"] = bad
            self.assertTrue(has(pattern_errors(p), "provider_scope"), bad)

    def test_body_size_cap_and_credential_shape(self):
        p = human_approved()
        p["body"] = "Keep it short. " * 200
        p["body_sha256"] = p["review"]["approved_body_sha256"] = ppr.body_digest(p["body"])
        self.assertTrue(has(pattern_errors(p), "exceeds"))
        p = human_approved()
        p["body"] = "Use the key sk-abcdefghijklmnopqrstuvwxyz when asked."
        p["body_sha256"] = p["review"]["approved_body_sha256"] = ppr.body_digest(p["body"])
        self.assertTrue(has(pattern_errors(p), "credential-shaped"))

    def test_duplicate_version_and_two_approved_versions_are_rejected(self):
        a = human_approved()
        reg = {**PATTERNS, "patterns": [a, copy.deepcopy(a)]}
        self.assertTrue(has(ppr.check_pattern_registry(reg, sources=SOURCES), "duplicate"))
        b = human_approved()
        b["version"] = "0.2.0"
        reg = {**PATTERNS, "patterns": [a, b]}
        self.assertTrue(has(ppr.check_pattern_registry(reg, sources=SOURCES), "more than one approved"))
        b["review"]["state"] = "archived"
        self.assertFalse(has(ppr.check_pattern_registry(reg, sources=SOURCES), "more than one approved"))

    def test_approved_content_is_immutable(self):
        old = {**PATTERNS, "patterns": [human_approved()]}
        self.assertEqual(ppr.check_immutable(old, copy.deepcopy(old)), [])
        changed = copy.deepcopy(old)
        changed["patterns"][0]["body"] += " More."
        self.assertTrue(has(ppr.check_immutable(old, changed), "body changed"))
        relabelled = copy.deepcopy(old)
        relabelled["patterns"][0]["license"]["status"] = "verified"
        self.assertTrue(has(ppr.check_immutable(old, relabelled), "license changed"))
        removed = {**PATTERNS, "patterns": []}
        self.assertTrue(has(ppr.check_immutable(old, removed), "removed"))
        demoted = copy.deepcopy(old)
        demoted["patterns"][0]["review"]["state"] = "proposed"
        self.assertTrue(has(ppr.check_immutable(old, demoted), "only archive"))
        archived = copy.deepcopy(old)
        archived["patterns"][0]["review"]["state"] = "archived"
        self.assertEqual(ppr.check_immutable(old, archived), [])

    def test_projection_only_for_approved_in_scope_unchanged_patterns(self):
        approved = human_approved()
        out = ppr.project(approved, "codex")
        self.assertEqual(out["body_sha256"], approved["body_sha256"])
        self.assertEqual(out["provenance"], approved["provenance"])
        for state_pattern in PATTERNS["patterns"]:
            with self.assertRaises(ValueError):
                ppr.project(state_pattern, "codex")
        with self.assertRaises(ValueError):
            ppr.project(approved, "some-new-cli")
        scoped = human_approved()
        scoped["provider_scope"] = ["claude"]
        self.assertEqual(ppr.project(scoped, "claude")["provider"], "claude")
        with self.assertRaises(ValueError):
            ppr.project(scoped, "codex")
        tampered = human_approved()
        tampered["body"] += " Sneaked in."
        with self.assertRaises(ValueError):
            ppr.project(tampered, "codex")

    def test_self_approval_is_detected_after_normalisation(self):
        for value in ("human: REPOSITORY-MAINTAINER", "human:Repository-Maintainer", "  Human:repository-maintainer ",
                      "repository-maintainer"):
            p = human_approved()
            p["review"]["approved_by"] = value
            self.assertTrue(has(pattern_errors(p), "cannot approve their own") or has(pattern_errors(p), "human:<name>"), value)
        p = human_approved()
        p["provenance"]["analyst"] = "someone-else"
        p["review"]["owner"] = "Owner  Person"
        p["review"]["approved_by"] = "human:owner person"
        self.assertTrue(has(pattern_errors(p), "cannot approve their own"))
        p["review"]["approved_by"] = "human:independent-approver"
        self.assertEqual(pattern_errors(p), [])

    def test_approved_review_fields_and_title_are_immutable(self):
        old = {**PATTERNS, "patterns": [human_approved()]}
        for field, value in (("approved_by", "human:other"), ("fixture_ref", "README.md"),
                             ("reviewed_at", "2027-01-01"), ("approved_body_sha256", "b" * 64)):
            new = copy.deepcopy(old)
            new["patterns"][0]["review"][field] = value
            self.assertTrue(has(ppr.check_immutable(old, new), field), field)
        new = copy.deepcopy(old)
        new["patterns"][0]["title"] = "Changed"
        self.assertTrue(has(ppr.check_immutable(old, new), "title"))

    def test_check_immutable_returns_errors_for_malformed_input(self):
        good = {**PATTERNS, "patterns": [human_approved()]}
        for bad in ({"patterns": [{"pattern_id": "x"}]}, {"patterns": [{"pattern_id": "a-b-c", "version": "1.0.0"}]},
                    {"patterns": "no"}, {}, {"patterns": [None]}):
            self.assertTrue(ppr.check_immutable(good, bad), bad)
            self.assertTrue(ppr.check_immutable(bad, good), bad)


class LifecycleTests(unittest.TestCase):
    def test_draft_and_deprecated_profiles_never_allow(self):
        chain = list(POLICIES)
        for status in ("draft", "deprecated"):
            entry = profile("implementation-worker")
            entry["status"] = status
            out = apr.effective_decision(entry, chain, "repository.write")
            self.assertEqual(out["decision"], "deny", status)
        entry = profile("implementation-worker")
        self.assertEqual(apr.effective_decision(entry, chain, "repository.write")["decision"], "allow")

    def _pair(self, old_status, new_status):
        base = profile("independent-reviewer")
        base["status"] = old_status
        newer = copy.deepcopy(base)
        newer.update(version="1.1.0", status=new_status, supersedes="1.0.0")
        definition = definition_of(base)
        definition["version"] = "1.1.0"
        newer["definition_sha256"] = apr.definition_digest(definition)
        return apr.check_profile_registry({**PROFILES, "profiles": [base, newer]},
                                          definitions={base["definition_ref"]: definition})

    def test_superseded_version_must_be_deprecated_once_successor_is_active(self):
        self.assertTrue(has(self._pair("active", "active"), "must be deprecated"))
        self.assertFalse(has(self._pair("deprecated", "active"), "must be deprecated"))
        self.assertFalse(has(self._pair("active", "draft"), "draft"))

    def test_predecessor_cannot_be_deprecated_while_successor_is_draft(self):
        self.assertTrue(has(self._pair("deprecated", "draft"), "only a draft"))


if __name__ == "__main__":
    unittest.main()
