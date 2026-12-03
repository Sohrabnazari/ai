import copy, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import agent_intelligence_contracts as aic  # noqa: E402

try:
    import jsonschema
except ImportError:  # CI may not have it; the logic tests still run
    jsonschema = None

CREATED = "2026-12-03T10:00:00Z"
TASK = {"task_ref": "TASK-42", "project_id": "alpha", "agent_id": "independent-reviewer",
        "allowed_scopes": ["global", "project"]}


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def source(sid, **overrides):
    base = {"source_id": sid, "scope": "project", "project_id": "alpha", "sensitivity": "internal",
            "trust": "reviewed", "revision": "abc123", "content": f"content of {sid}", "priority": 10}
    base.update(overrides)
    return base


def compile_(candidates, budget=1000, task=None):
    return aic.compile_context(task or TASK, candidates, budget_tokens=budget, created_at=CREATED)


def schema(name):
    return load(f"schemas/{name}.schema.json")


CATALOG = load("registry/workflow-catalog.example.json")
COMPAT = load("registry/provider-compatibility.example.json")


def cap(name, support="supported", level="documented", ref="docs/provider-compatibility.md"):
    return {"capability": name, "support": support, "evidence_level": level, "evidence_ref": ref}


def registry(*providers):
    return {"schema_version": "1.0.0", "registry_id": "t", "providers": list(providers)}


def provider(name="claude", version_range=">=1.0.0,<2.0.0", capabilities=()):
    return {"provider": name, "version_range": version_range, "capabilities": list(capabilities)}


def step(sid, deps=(), caps=(), action="explore", description="Map the relevant files."):
    return {"id": f"step-{sid}", "action": action, "description": description,
            "depends_on": [f"step-{d}" for d in deps],
            "required_capabilities": list(caps), "outputs": ["out_" + sid.replace("-", "_")]}


def workflow(steps, caps=("repository.read",), wid="wf-one"):
    return {"id": wid, "version": "1.0.0", "kind": "research", "purpose": "Collect evidence.",
            "required_capabilities": list(caps), "steps": steps}


def catalog(workflows, caps=("repository.read",)):
    return {"schema_version": "1.0.0", "catalog_id": "test-catalog", "version": "1.0.0",
            "capabilities": list(caps), "workflows": workflows}


class ContextCompilerTests(unittest.TestCase):
    def test_in_scope_source_is_included_with_revision_and_trust(self):
        result = compile_([source("adr-1")])
        item = result["package"]["items"][0]
        self.assertEqual((item["source_id"], item["scope"], item["trust"], item["revision"]),
                         ("adr-1", "project", "reviewed", "abc123"))

    def test_out_of_scope_source_is_dropped_and_reported(self):
        result = compile_([source("private-note", scope="private", project_id=None)])
        self.assertEqual(result["package"]["items"], [])
        self.assertEqual(result["package"]["omissions"], [{"source_id": "private-note", "reason": "out_of_scope"}])

    def test_private_scope_is_included_only_when_task_allows_it(self):
        task = dict(TASK, allowed_scopes=["global", "project", "private"])
        result = compile_([source("private-note", scope="private", project_id=None)], task=task)
        self.assertEqual([i["source_id"] for i in result["package"]["items"]], ["private-note"])

    def test_source_from_another_project_is_dropped(self):
        result = compile_([source("beta-adr", project_id="beta")])
        self.assertEqual(result["package"]["omissions"], [{"source_id": "beta-adr", "reason": "other_project"}])
        self.assertEqual(result["package"]["items"], [])

    def test_project_scoped_source_without_project_id_is_not_trusted_as_ours(self):
        result = compile_([source("orphan", project_id=None)])
        self.assertEqual(result["package"]["omissions"][0]["reason"], "other_project")

    def test_global_source_tagged_with_foreign_project_is_dropped(self):
        result = compile_([source("sneaky", scope="global", project_id="beta")])
        self.assertEqual(result["package"]["omissions"][0]["reason"], "other_project")

    def test_secret_source_is_never_included_even_in_scope(self):
        result = compile_([source("key-file", sensitivity="secret")])
        self.assertEqual(result["package"]["items"], [])
        self.assertEqual(result["package"]["omissions"], [{"source_id": "redacted-" + aic.sha256_text("key-file")[:16], "reason": "secret"}])

    def test_secret_content_never_appears_in_serialized_output(self):
        secret = "TOP-SECRET-VALUE-123"
        result = compile_([source("key-file", sensitivity="secret", content=secret), source("adr-1")])
        self.assertNotIn(secret, json.dumps(result))
        self.assertNotIn("key-file", json.dumps(result["package"]["items"]))

    def test_quarantined_source_is_dropped(self):
        result = compile_([source("raw-dump", trust="quarantined")])
        self.assertEqual(result["package"]["omissions"], [{"source_id": "redacted-" + aic.sha256_text("raw-dump")[:16], "reason": "quarantined"}])

    def test_budget_is_respected_and_priority_wins(self):
        small = source("low", priority=1, content="x" * 40, token_estimate=10)
        big = source("high", priority=9, content="y" * 40, token_estimate=30)
        result = compile_([small, big], budget=35)
        self.assertEqual([i["source_id"] for i in result["package"]["items"]], ["high"])
        self.assertEqual(result["package"]["omissions"], [{"source_id": "low", "reason": "budget"}])
        self.assertLessEqual(result["package"]["budget"]["used"], result["package"]["budget"]["limit"])

    def test_budget_skips_an_oversize_source_and_fits_a_later_one(self):
        result = compile_([source("a", priority=5, token_estimate=50), source("b", priority=4, token_estimate=5)], budget=20)
        self.assertEqual([i["source_id"] for i in result["package"]["items"]], ["b"])
        self.assertEqual(result["package"]["budget"]["used"], 5)

    def test_token_estimate_defaults_to_length_based_count(self):
        result = compile_([source("a", content="x" * 400)], budget=100)
        self.assertEqual(result["package"]["budget"]["used"], 100)
        self.assertEqual(aic.estimate_tokens("abcd"), 1)

    def test_duplicate_content_is_deduplicated_keeping_highest_priority(self):
        result = compile_([source("copy-a", content="same", priority=1), source("copy-b", content="same", priority=9)])
        self.assertEqual([i["source_id"] for i in result["package"]["items"]], ["copy-b"])
        self.assertEqual(result["package"]["omissions"], [{"source_id": "copy-a", "reason": "duplicate"}])

    def test_output_is_deterministic_regardless_of_input_order(self):
        items = [source("a", priority=3), source("b", priority=3), source("c", priority=7)]
        first = compile_(items)
        second = compile_(list(reversed(items)))
        self.assertEqual(first, second)

    def test_content_hash_changes_when_content_changes(self):
        base = compile_([source("a", content="one")])
        changed = compile_([source("a", content="two")])
        self.assertNotEqual(base["package_sha256"], changed["package_sha256"])
        self.assertNotEqual(base["package"]["package_id"], changed["package"]["package_id"])

    def test_package_id_and_hash_are_stable_across_calls(self):
        items = [source("a"), source("b", content="other")]
        self.assertEqual(compile_(items)["package_sha256"], compile_(items)["package_sha256"])
        self.assertTrue(compile_(items)["package"]["package_id"].startswith("ctx-"))

    def test_created_at_is_required_for_reproducible_output(self):
        with self.assertRaises(ValueError):
            aic.compile_context(TASK, [source("a")], budget_tokens=10, created_at="")

    def test_unknown_task_scope_is_rejected(self):
        with self.assertRaises(ValueError):
            compile_([source("a")], task=dict(TASK, allowed_scopes=["global", "everything"]))

    def test_unknown_candidate_scope_is_rejected(self):
        with self.assertRaises(ValueError):
            compile_([source("a", scope="planet")])

    def test_budget_must_be_positive(self):
        with self.assertRaises(ValueError):
            compile_([source("a")], budget=0)

    def test_compile_result_passes_its_own_invariant_check(self):
        result = compile_([source("a"), source("b", sensitivity="secret"), source("c", project_id="beta")])
        self.assertEqual(aic.check_compile_result(result), [])

    def test_check_refuses_budget_overrun(self):
        result = compile_([source("a")])
        result["package"]["budget"]["used"] = result["package"]["budget"]["limit"] + 1
        self.assertIn("budget used exceeds limit", aic.check_compile_result(result))

    def test_check_refuses_item_scope_not_authorized(self):
        result = compile_([source("a")])
        result["package"]["scopes"] = ["global"]
        self.assertTrue(any("not authorized" in e for e in aic.check_compile_result(result)))

    def test_check_refuses_tampered_package(self):
        result = compile_([source("a")])
        result["package"]["items"][0]["trust"] = "verified"
        self.assertIn("package_sha256 does not match the package", aic.check_compile_result(result))

    def test_check_refuses_item_added_after_compilation(self):
        result = compile_([source("a")])
        self.assertEqual(aic.check_compile_result(result), [])
        smuggled = dict(result["package"]["items"][0], source_id="key-file")
        result["package"]["items"].append(smuggled)
        result["content_sha256"]["key-file"] = "0" * 64
        self.assertIn("package_sha256 does not match the package", aic.check_compile_result(result))

    def test_secret_source_cannot_be_both_omitted_and_included(self):
        result = compile_([source("key-file", sensitivity="secret")])
        omitted_id = result["package"]["omissions"][0]["source_id"]
        result["package"]["items"].append({"source_id": omitted_id, "scope": "project", "trust": "reviewed",
                                           "revision": "r", "reason": "forged"})
        result["content_sha256"][omitted_id] = "0" * 64
        errors = aic.check_compile_result(result)
        self.assertTrue(any("both included and omitted" in e for e in errors))

    def test_compile_result_validates_against_schema(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        result = compile_([source("a"), source("b", sensitivity="secret")])
        jsonschema.validate(result, schema("context-compile-result"))

    def test_package_block_shape_matches_existing_context_package_schema(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        result = compile_([source("a"), source("b", project_id="beta")])
        jsonschema.validate(result["package"], schema("context-package"))


class WorkflowCatalogTests(unittest.TestCase):
    def test_example_catalog_is_valid_against_example_registry(self):
        # The example registry records no supported, evidenced workflow capability except instructions.project,
        # so the honest check is the recorded (vocabulary) resolution.
        self.assertEqual(aic.check_workflow_catalog(CATALOG, COMPAT, resolution="recorded"), [])
        self.assertTrue(aic.check_workflow_catalog(CATALOG, COMPAT))

    def test_example_catalog_validates_against_schema(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        jsonschema.validate(CATALOG, schema("workflow-catalog"))
        jsonschema.validate(COMPAT, schema("provider-compatibility-registry"))

    def test_example_registry_supports_only_instructions_for_two_or_more_providers(self):
        # Honest outcome: no workflow capability has documented evidence in the example registry.
        # Recorded entries exist for two or more providers, but none is supported.
        for name in CATALOG["capabilities"]:
            self.assertEqual(aic.resolve_capability(COMPAT, name), [], name)
            recorded = {e["provider"] for e in aic.resolve_capability(COMPAT, name, "recorded")}
            self.assertGreaterEqual(len(recorded), 2, name)
        supported = {e["provider"] for e in aic.resolve_capability(COMPAT, "instructions.project")}
        self.assertEqual(supported, {"claude", "codex", "cursor", "gemini", "grok"})

    def test_dependency_cycle_is_rejected(self):
        steps = [step("a", deps=["c"]), step("b", deps=["a"]), step("c", deps=["b"])]
        errors = aic.check_workflow_catalog(catalog([workflow(steps)]))
        self.assertTrue(any("cycle" in e for e in errors))
        with self.assertRaises(ValueError):
            aic.topological_order(steps)

    def test_self_dependency_is_rejected(self):
        errors = aic.check_workflow_catalog(catalog([workflow([step("a", deps=["a"])])]))
        self.assertTrue(any("itself" in e for e in errors))

    def test_unknown_dependency_is_rejected(self):
        errors = aic.check_workflow_catalog(catalog([workflow([step("a", deps=["ghost"])])]))
        self.assertTrue(any("unknown step step-ghost" in e for e in errors))

    def test_topological_order_respects_dependencies(self):
        steps = [step("c", deps=["b"]), step("a"), step("b", deps=["a"])]
        order = aic.topological_order(steps)
        self.assertLess(order.index("step-a"), order.index("step-b"))
        self.assertLess(order.index("step-b"), order.index("step-c"))

    def test_provider_command_in_neutral_description_is_rejected(self):
        bad = workflow([step("a", description="Run codex exec on the repo")])
        errors = aic.check_workflow_catalog(catalog([bad]))
        self.assertTrue(any("names a provider" in e for e in errors))

    def test_shell_style_command_in_neutral_field_is_rejected(self):
        bad = workflow([step("a", description="Execute `npm test --watch`")])
        errors = aic.check_workflow_catalog(catalog([bad]))
        self.assertTrue(any("command shape" in e for e in errors))

    def test_provider_name_in_workflow_purpose_is_rejected(self):
        bad = dict(workflow([step("a")]), purpose="Use Claude to plan the work.")
        self.assertTrue(any("names a provider" in e for e in aic.check_workflow_catalog(catalog([bad]))))

    def test_provider_name_inside_capability_id_is_rejected(self):
        errors = aic.check_workflow_catalog(catalog([workflow([step("a")])], caps=("claude.read",)))
        self.assertTrue(any("names a provider" in e for e in errors))

    def test_capability_without_provider_entry_is_unresolvable(self):
        errors = aic.check_workflow_catalog(catalog([workflow([step("a")])], caps=("repository.read", "git.push")), COMPAT)
        self.assertTrue(any("git.push" in e and "does not resolve" in e for e in errors))

    def test_unverified_only_capability_resolves_as_recorded_but_not_as_supported(self):
        reg = registry(provider("claude", capabilities=[cap("repository.read", "unsupported", "unverified", None)]))
        self.assertEqual(aic.check_workflow_catalog(catalog([workflow([step("a")])]), reg, resolution="recorded"), [])
        self.assertTrue(aic.check_workflow_catalog(catalog([workflow([step("a")])]), reg))
        self.assertFalse(aic.lookup(reg, "claude", "1.5.0", "repository.read")["supported"])

    def test_step_capability_must_be_declared_by_its_workflow(self):
        bad = workflow([step("a", caps=["repository.write"])], caps=("repository.read",))
        errors = aic.check_workflow_catalog(catalog([bad], caps=("repository.read", "repository.write")))
        self.assertTrue(any("does not declare" in e for e in errors))

    def test_duplicate_step_ids_are_rejected(self):
        errors = aic.check_workflow_catalog(catalog([workflow([step("a"), step("a")])]))
        self.assertTrue(any("duplicate step ids" in e for e in errors))

    def test_unknown_action_is_rejected(self):
        bad = step("a", action="deploy")
        self.assertTrue(any("unknown action" in e for e in aic.check_workflow_catalog(catalog([workflow([bad])]))))

    def test_require_valid_catalog_raises_and_returns_orders(self):
        with self.assertRaises(ValueError):
            aic.require_valid_catalog(catalog([workflow([step("a", deps=["a"])])]))
        orders = aic.require_valid_catalog(CATALOG, COMPAT, resolution="recorded")
        self.assertEqual(orders["plan-task"], ["intake", "map", "plan"])


class CompatibilityRegistryTests(unittest.TestCase):
    def test_example_registry_is_valid(self):
        self.assertEqual(aic.check_compat_registry(COMPAT), [])

    def test_example_registry_uses_only_the_allowed_providers(self):
        self.assertEqual({e["provider"] for e in COMPAT["providers"]}, {"claude", "codex", "cursor", "gemini", "grok"})

    def test_example_unverified_items_are_recorded_as_unsupported(self):
        for entry in COMPAT["providers"]:
            for record in entry["capabilities"]:
                if record["evidence_level"] == "unverified":
                    self.assertEqual(record["support"], "unsupported")
                    self.assertIsNone(record["evidence_ref"])

    def test_unverified_capability_is_treated_as_unsupported(self):
        result = aic.lookup(COMPAT, "claude", "1.0.0", "repository.read")
        self.assertFalse(result["supported"])
        self.assertIn("unverified", result["reason"])

    def test_documented_capability_is_supported_with_reference(self):
        result = aic.lookup(COMPAT, "codex", "0.1.0", "instructions.project")
        self.assertTrue(result["supported"])
        self.assertEqual(result["evidence_ref"], "docs/provider-compatibility.md")

    def test_supported_without_evidence_reference_is_refused(self):
        with self.assertRaises(ValueError):
            aic.make_capability("repository.read", support="supported", evidence_level="documented", evidence_ref=None)

    def test_supported_on_unverified_evidence_is_refused(self):
        with self.assertRaises(ValueError):
            aic.make_capability("repository.read", support="supported", evidence_level="unverified", evidence_ref="docs/x.md")

    def test_check_flags_supported_without_evidence_in_raw_registry(self):
        bad = registry(provider("claude", capabilities=[cap("repository.read", "supported", "observed", None)]))
        self.assertTrue(any("without evidence reference" in e for e in aic.check_compat_registry(bad)))

    def test_check_flags_unverified_marked_supported(self):
        bad = registry(provider("claude", capabilities=[cap("repository.read", "supported", "unverified", "docs/x.md")]))
        self.assertTrue(any("unverified capability cannot be supported" in e for e in aic.check_compat_registry(bad)))

    def test_provider_outside_allowed_set_is_rejected(self):
        bad = registry(provider("opencode", capabilities=[]))
        self.assertTrue(any("not in the allowed set" in e for e in aic.check_compat_registry(bad)))

    def test_version_outside_range_is_unsupported(self):
        reg =registry(provider("claude", ">=1.0.0,<2.0.0", [cap("instructions.project")]))
        self.assertFalse(aic.lookup(reg, "claude", "2.0.0", "instructions.project")["supported"])
        self.assertFalse(aic.lookup(reg, "claude", "0.9.9", "instructions.project")["supported"])

    def test_range_bounds_are_inclusive_and_exclusive_as_written(self):
        self.assertTrue(aic.version_in_range("1.0.0", ">=1.0.0,<2.0.0"))
        self.assertFalse(aic.version_in_range("2.0.0", ">=1.0.0,<2.0.0"))
        self.assertTrue(aic.version_in_range("1.2.3", "1.2.3"))
        self.assertFalse(aic.version_in_range("1.2.4", "1.2.3"))

    def test_invalid_range_text_is_rejected(self):
        with self.assertRaises(ValueError):
            aic.parse_range("latest")
        with self.assertRaises(ValueError):
            aic.version_in_range("1.0", ">=1.0.0")

    def test_unknown_provider_lookup_is_unsupported(self):
        self.assertFalse(aic.lookup(COMPAT, "opencode", "1.0.0", "repository.read")["supported"])

    def test_ambiguous_overlapping_ranges_are_unsupported(self):
        reg = registry(provider("codex", ">=1.0.0", [cap("instructions.project")]),
                       provider("codex", ">=1.5.0", [cap("instructions.project")]))
        self.assertFalse(aic.lookup(reg, "codex", "1.6.0", "instructions.project")["supported"])

    def test_capability_not_recorded_is_unsupported(self):
        self.assertFalse(aic.lookup(COMPAT, "grok", "0.1.0", "git.push")["supported"])

    def test_compat_registry_validates_against_schema(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        jsonschema.validate(COMPAT, schema("provider-compatibility-registry"))

    def test_schema_rejects_supported_without_reference(self):
        if jsonschema is None:
            self.skipTest("jsonschema not installed")
        bad = copy.deepcopy(COMPAT)
        bad["providers"][0]["capabilities"][0]["evidence_ref"] = None
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema("provider-compatibility-registry"))


class ReviewRegressionTests(unittest.TestCase):
    """Regression tests for the independent review of be8761f."""

    # Defect 1: lookup must refuse supported without a documented/observed level and a reference.
    def test_lookup_refuses_supported_without_reference(self):
        reg = registry(provider("claude", "1.0.0", [cap("repository.read", "supported", "documented", None)]))
        result = aic.lookup(reg, "claude", "1.0.0", "repository.read")
        self.assertFalse(result["supported"])
        self.assertIn("evidence", result["reason"])

    def test_lookup_refuses_supported_with_missing_or_unknown_evidence_level(self):
        for level in (None, "verified"):
            reg = registry(provider("claude", "1.0.0", [cap("repository.read", "supported", level, "docs/x.md")]))
            self.assertFalse(aic.lookup(reg, "claude", "1.0.0", "repository.read")["supported"], level)

    # Defect 2: provider spellings in neutral fields, ids and outputs fail closed.
    def test_neutral_descriptions_reject_provider_spellings(self):
        for text in ("Use ClaudeCode to plan.", "Run claude_code now.", "Ask Opus to map files.",
                     "Hand off to Sonnet.", "Use an AIDER session."):
            bad = workflow([step("a", description=text)])
            errors = aic.check_workflow_catalog(catalog([bad]))
            self.assertTrue(any("names a provider" in e for e in errors), text)

    def test_provider_spelling_in_workflow_id_is_rejected(self):
        bad = dict(workflow([step("a")]), id="codex-review")
        self.assertTrue(any("names a provider" in e for e in aic.check_workflow_catalog(catalog([bad]))))

    def test_provider_spelling_in_step_id_and_output_is_rejected(self):
        bad_step = dict(step("a"), id="gemini-map")
        self.assertTrue(any("names a provider" in e for e in aic.check_workflow_catalog(catalog([workflow([bad_step])]))))
        bad_out = dict(step("a"), outputs=["grok_notes"])
        self.assertTrue(any("names a provider" in e for e in aic.check_workflow_catalog(catalog([workflow([bad_out])]))))

    # Defect 3: a source cannot claim zero tokens.
    def test_token_claim_cannot_undercount_the_budget(self):
        result = compile_([source("a", content="x" * 400, token_estimate=0)], budget=100)
        self.assertEqual(result["package"]["budget"]["used"], 100)
        result = compile_([source("b", content="x" * 400, token_estimate=0)], budget=50)
        self.assertEqual(result["package"]["omissions"], [{"source_id": "b", "reason": "budget"}])

    # Defect 4: secret and quarantined ids are not echoed; ids follow a safe opaque pattern.
    def test_secret_source_id_is_reported_only_as_a_hash(self):
        raw = "tenant-acme-keyfile"
        result = compile_([source(raw, sensitivity="secret")])
        self.assertNotIn(raw, json.dumps(result))
        omission = result["package"]["omissions"][0]
        self.assertEqual(omission["reason"], "secret")
        self.assertEqual(omission["source_id"], "redacted-" + aic.sha256_text(raw)[:16])

    def test_quarantined_source_id_is_reported_only_as_a_hash(self):
        raw = "raw-dump-from-web"
        result = compile_([source(raw, trust="quarantined")])
        self.assertNotIn(raw, json.dumps(result))

    def test_source_id_outside_safe_pattern_is_rejected(self):
        for bad in ("bad id!", "a" * 129, "x;rm", ""):
            with self.assertRaises(ValueError, msg=bad):
                compile_([source(bad)])

    # Defect 5: capability resolution must be able to demand supported evidence.
    def test_unverified_only_capability_fails_supported_resolution(self):
        reg = registry(provider("claude", "1.0.0", [cap("repository.read", "unsupported", "unverified", None)]))
        self.assertTrue(aic.check_workflow_catalog(catalog([workflow([step("a")])]), reg))
        self.assertEqual(aic.check_workflow_catalog(catalog([workflow([step("a")])]), reg, resolution="recorded"), [])

    def test_two_supported_providers_resolve_with_documented_evidence(self):
        reg = registry(provider("claude", "1.0.0", [cap("repository.read", "supported", "documented", "docs/a.md")]),
                       provider("codex", "1.0.0", [cap("repository.read", "supported", "observed", "docs/b.md")]))
        supported = {e["provider"] for e in aic.resolve_capability(reg, "repository.read")}
        self.assertEqual(supported, {"claude", "codex"})

    # Minor: plain X.Y.Z only; pre-release lookups are unsupported, not raised.
    def test_parse_version_rejects_whitespace_and_non_ascii_digits(self):
        for bad in (" 1.0.0", "1.0.0 ", "١.0.0", "1.0.0-rc1"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                aic.parse_version(bad)

    def test_pre_release_lookup_is_unsupported(self):
        reg = registry(provider("claude", ">=1.0.0", [cap("instructions.project")]))
        result = aic.lookup(reg, "claude", "1.0.0-rc1", "instructions.project")
        self.assertFalse(result["supported"])

    # Minor: overlapping ranges for one provider are flagged; adjacent ranges are not.
    def test_overlapping_ranges_for_one_provider_are_flagged(self):
        reg = registry(provider("codex", ">=1.0.0,<2.0.0", [cap("instructions.project")]),
                       provider("codex", ">=1.5.0,<3.0.0", [cap("instructions.project")]))
        self.assertTrue(any("overlap" in e for e in aic.check_compat_registry(reg)))

    def test_adjacent_ranges_are_not_overlapping(self):
        reg = registry(provider("codex", ">=1.0.0,<2.0.0", [cap("instructions.project")]),
                       provider("codex", ">=2.0.0,<3.0.0", [cap("instructions.project")]))
        self.assertEqual(aic.check_compat_registry(reg), [])


if __name__ == "__main__":
    unittest.main()
