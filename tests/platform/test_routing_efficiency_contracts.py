import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import routing_efficiency_contracts as rec  # noqa: E402

try:
    import jsonschema
except ImportError:  # CI may not have it; the logic tests still run
    jsonschema = None

NOW = "2026-12-03T12:00:00Z"
REGISTRY = rec.load_registry()


def schema(name):
    return json.loads((ROOT / f"schemas/{name}.schema.json").read_text())


def check_schema(name, instance):
    jsonschema.Draft202012Validator(schema(name)).validate(instance)


def task(**over):
    base = {"kind": "exploration", "size": "s", "risk": "low", "needs_write": False, "context_size": 1000}
    base.update(over)
    return base


def registry_with(mutate):
    reg = copy.deepcopy(REGISTRY)
    mutate(reg)
    return reg


def event(event_id, timestamp="2026-12-03T10:00:00Z", **over):
    base = {"event_id": event_id, "provider": "claude-code", "model": "haiku", "billing_mode": "subscription",
            "timestamp": timestamp, "input_tokens": 100, "output_tokens": 50, "cache_read_tokens": 0,
            "cache_write_tokens": 0}
    base.update(over)
    return base


def allowance(**over):
    base = copy.deepcopy(REGISTRY["allowance"])
    base.update(over)
    return base


def turn(ts, prefix="p1", prefix_tokens=1000, context=2000):
    return {"timestamp": ts, "prefix_id": prefix, "prefix_tokens": prefix_tokens, "context_tokens": context}


class RegistryTests(unittest.TestCase):
    def test_registry_example_loads_and_validates(self):
        rec.validate_registry(REGISTRY)
        self.assertEqual(REGISTRY["status"], "synthetic_example")

    def test_registry_rejects_missing_claude_provider(self):
        bad = registry_with(lambda r: r.update(providers=[p for p in r["providers"] if p["id"] != "claude-code"]))
        with self.assertRaises(rec.ContractError):
            rec.validate_registry(bad)

    def test_registry_rejects_threshold_order(self):
        bad = registry_with(lambda r: r["allowance"].update(warn_utilization=0.95, block_utilization=0.9))
        with self.assertRaises(rec.ContractError):
            rec.validate_registry(bad)

    def test_registry_rejects_cache_thresholds_out_of_order(self):
        bad = registry_with(lambda r: r["cache_policy"].update(compact_at_tokens=200000, clear_at_tokens=180000))
        with self.assertRaises(rec.ContractError):
            rec.validate_registry(bad)


class TaskClassificationTests(unittest.TestCase):
    def test_kind_maps_to_tier(self):
        self.assertEqual(rec.classify_task(task(), registry=REGISTRY)["tier"], "lightweight")
        self.assertEqual(rec.classify_task(task(kind="architecture"), registry=REGISTRY)["tier"], "advanced")

    def test_high_risk_floor_raises_tier(self):
        out = rec.classify_task(task(kind="documentation", risk="high"), registry=REGISTRY)
        self.assertEqual(out["tier"], "advanced")
        self.assertIn("risk_floor:high->advanced", out["matched_rules"])

    def test_large_size_bumps_one_tier(self):
        out = rec.classify_task(task(kind="ui_component", size="l"), registry=REGISTRY)
        self.assertEqual(out["tier"], "advanced")
        self.assertIn("size_or_context_bump:+1", out["matched_rules"])

    def test_large_context_bumps_tier(self):
        out = rec.classify_task(task(context_size=150000), registry=REGISTRY)
        self.assertEqual(out["tier"], "standard")

    def test_unknown_kind_is_rejected_not_defaulted(self):
        with self.assertRaises(rec.ContractError):
            rec.classify_task(task(kind="mystery"), registry=REGISTRY)

    def test_unknown_task_field_is_rejected(self):
        with self.assertRaises(rec.ContractError):
            rec.classify_task(task(owner="someone"), registry=REGISTRY)

    def test_needs_write_must_be_boolean(self):
        with self.assertRaises(rec.ContractError):
            rec.classify_task(task(needs_write="yes"), registry=REGISTRY)


class ProviderRoutingTests(unittest.TestCase):
    def test_cheapest_eligible_route_is_explained(self):
        out = rec.route_task(task(), registry=REGISTRY)
        self.assertEqual(out["decision"], "routed")
        self.assertEqual((out["provider_id"], out["model"]), ("claude-code", "haiku"))
        self.assertIn("cheapest_eligible:claude-code/haiku", out["matched_rules"])
        self.assertTrue(out["explanation"])

    def test_unverified_provider_never_chosen_even_when_api_allowed(self):
        out = rec.route_task(task(kind="architecture"), allow_api_billing=True, registry=REGISTRY)
        self.assertNotEqual(out["provider_id"], "alt-api-example")
        reasons = {r["model"]: r["reason"] for r in out["rejected_candidates"] if r["provider_id"] == "alt-api-example"}
        self.assertEqual(reasons["alt-large"], "entitlement_unknown")

    def test_unverified_capability_is_rejected(self):
        def mutate(r):
            r["providers"][0]["capability_verified"] = False
        out = rec.route_task(task(), registry=registry_with(mutate))
        self.assertEqual(out["decision"], "blocked")
        self.assertTrue(all(c["reason"] == "capability_unverified" for c in out["rejected_candidates"]
                            if c["provider_id"] == "claude-code"))

    def test_unknown_entitlement_fails_closed(self):
        def mutate(r):
            r["providers"][0]["entitlement"] = "unknown"
        out = rec.route_task(task(), registry=registry_with(mutate))
        self.assertEqual(out["decision"], "blocked")
        self.assertIsNone(out["provider_id"])
        self.assertIn("entitlement_unknown", {c["reason"] for c in out["rejected_candidates"]})

    def test_denied_entitlement_is_rejected(self):
        def mutate(r):
            r["providers"][0]["entitlement"] = "denied"
        out = rec.route_task(task(), registry=registry_with(mutate))
        self.assertIn("entitlement_denied", {c["reason"] for c in out["rejected_candidates"]})

    def test_unknown_billing_is_rejected(self):
        def mutate(r):
            r["providers"][0]["billing_mode"] = "unknown"
        out = rec.route_task(task(), registry=registry_with(mutate))
        self.assertEqual(out["decision"], "blocked")

    def test_api_billing_needs_explicit_allow(self):
        out = rec.route_task(task(), registry=REGISTRY)
        api = [c for c in out["rejected_candidates"] if c["provider_id"] == "alt-api-example"]
        self.assertTrue(api and all(c["reason"] == "api_billing_not_allowed" for c in api))

    def test_no_eligible_candidate_returns_blocked_with_reasons(self):
        def mutate(r):
            r["providers"][0]["entitlement"] = "denied"
        out = rec.route_task(task(), allow_api_billing=True, registry=registry_with(mutate))
        self.assertEqual(out["decision"], "blocked")
        self.assertEqual(out["eligible_count"], 0)
        self.assertIn("no_eligible_candidate:fail_closed", out["matched_rules"])
        self.assertTrue(out["rejected_candidates"])

    def test_write_task_skips_non_write_capable_model(self):
        def mutate(r):
            r["providers"][0]["models"][0]["write_capable"] = False
        out = rec.route_task(task(needs_write=True), registry=registry_with(mutate))
        self.assertEqual(out["model"], "sonnet")
        self.assertIn("write_not_supported", {c["reason"] for c in out["rejected_candidates"]})

    def test_context_larger_than_every_model_blocks(self):
        out = rec.route_task(task(context_size=250000), registry=REGISTRY)
        self.assertEqual(out["decision"], "blocked")
        self.assertIn("context_too_small", {c["reason"] for c in out["rejected_candidates"]})

    def test_routing_is_deterministic(self):
        self.assertEqual(rec.route_task(task(kind="integration"), registry=REGISTRY),
                         rec.route_task(task(kind="integration"), registry=REGISTRY))

    @unittest.skipUnless(jsonschema, "jsonschema not installed")
    def test_route_outputs_validate_against_schema(self):
        check_schema("task-classification", rec.route_task(task(), registry=REGISTRY))
        def mutate(r):
            r["providers"][0]["entitlement"] = "unknown"
        check_schema("task-classification", rec.route_task(task(), registry=registry_with(mutate)))


class FailClosedRegistryTests(unittest.TestCase):
    def test_typo_entitlement_on_supplied_registry_raises_not_routes(self):
        def mutate(r):
            r["providers"][0]["entitlement"] = "pending"
        with self.assertRaises(rec.ContractError):
            rec.route_task(task(), registry=registry_with(mutate))

    def test_string_false_capability_raises(self):
        def mutate(r):
            r["providers"][0]["capability_verified"] = "false"
        with self.assertRaises(rec.ContractError):
            rec.route_task(task(), registry=registry_with(mutate))

    def test_missing_entitlement_raises(self):
        def mutate(r):
            del r["providers"][0]["entitlement"]
        with self.assertRaises(rec.ContractError):
            rec.route_task(task(), registry=registry_with(mutate))

    def test_gate_is_allowlist_when_reached_directly(self):
        cls = rec.classify_task(task(), registry=REGISTRY)
        provider = dict(REGISTRY["providers"][0], entitlement="pending")
        self.assertEqual(rec._candidate_rejection(provider, provider["models"][0], cls, False), "entitlement_unknown")
        provider = dict(REGISTRY["providers"][0], capability_verified="yes")
        self.assertEqual(rec._candidate_rejection(provider, provider["models"][0], cls, False), "capability_unverified")

    def test_every_entry_point_validates_supplied_registry(self):
        def mutate(r):
            r["providers"][0]["models"][0]["cost_rank"] = -1
        bad = registry_with(mutate)
        with self.assertRaises(rec.ContractError):
            rec.classify_task(task(), registry=bad)
        with self.assertRaises(rec.ContractError):
            rec.route_claude(task(), registry=bad)
        with self.assertRaises(rec.ContractError):
            rec.plan_subagent_batches([{"id": "a", "owner_files": ["x.py"]}], registry=bad)

    def test_non_object_provider_raises(self):
        with self.assertRaises(rec.ContractError):
            rec.route_task(task(), registry=registry_with(lambda r: r["providers"].append("claude-code")))


class UsageReconciliationTests(unittest.TestCase):
    def test_in_window_subscription_events_are_counted(self):
        out = rec.reconcile_usage([event("e1"), event("e2")], allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["counted"], 2)
        self.assertEqual(out["totals"]["input_tokens"], 200)
        self.assertEqual(out["decision"], "allow")

    def test_duplicate_event_id_is_ignored_and_counted(self):
        out = rec.reconcile_usage([event("e1"), event("e1")], allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["counted"], 1)
        self.assertEqual(out["counts"]["duplicates_ignored"], 1)
        self.assertEqual(out["counts"]["duplicate_conflicts"], 0)

    def test_duplicate_with_different_content_is_flagged(self):
        out = rec.reconcile_usage([event("e1"), event("e1", input_tokens=999)],
                                  allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["duplicate_conflicts"], 1)
        self.assertEqual(out["totals"]["input_tokens"], 100)

    def test_negative_tokens_reject_only_that_event(self):
        out = rec.reconcile_usage([event("bad", input_tokens=-5), event("ok")],
                                  allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["rejected"], 1)
        self.assertEqual(out["rejected_events"][0]["event_id"], "bad")
        self.assertEqual(out["counts"]["counted"], 1)

    def test_missing_numeric_field_is_rejected(self):
        bad = event("e1")
        del bad["cache_read_tokens"]
        out = rec.reconcile_usage([bad], allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["rejected"], 1)

    def test_boolean_and_float_numbers_are_rejected(self):
        out = rec.reconcile_usage([event("b", output_tokens=True), event("f", output_tokens=1.5),
                                   event("n", output_tokens=float("nan"))],
                                  allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["rejected"], 3)
        self.assertEqual(out["counts"]["counted"], 0)

    def test_naive_timestamp_is_rejected(self):
        out = rec.reconcile_usage([event("e1", timestamp="2026-12-03T10:00:00")],
                                  allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["rejected"], 1)

    def test_content_fields_are_rejected(self):
        out = rec.reconcile_usage([event("e1", prompt="secret text")], allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["rejected"], 1)
        self.assertEqual(out["counts"]["counted"], 0)

    def test_api_metered_events_excluded_from_subscription_allowance(self):
        out = rec.reconcile_usage([event("api", billing_mode="api_metered")],
                                  allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["excluded_scope"], 1)
        self.assertEqual(out["counts"]["counted"], 0)

    def test_window_start_inclusive_end_exclusive(self):
        out = rec.reconcile_usage([event("start", timestamp="2026-12-01T00:00:00Z"),
                                   event("end", timestamp="2026-12-08T00:00:00Z")],
                                  allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["counted"], 1)
        self.assertEqual(out["counts"]["out_of_window"], 1)

    def test_warn_threshold_is_inclusive(self):
        # now is 6 days into the window: projected exhaustion (Dec 9) falls after the window end, so only
        # the utilization threshold can produce the warn
        out = rec.reconcile_usage([event("e1", input_tokens=3750000, output_tokens=0)],
                                  allowance=allowance(observed_at="2026-12-06T23:00:00Z"),
                                  now="2026-12-07T00:00:00Z")
        self.assertEqual(out["utilization"], 0.75)
        self.assertEqual(out["decision"], "warn")
        self.assertEqual(out["reasons"], ["utilization_at_or_above_warn"])

    def test_block_threshold_is_inclusive_and_just_below_warns(self):
        at = rec.reconcile_usage([event("e1", input_tokens=4500000, output_tokens=0)],
                                 allowance=REGISTRY["allowance"], now=NOW)
        below = rec.reconcile_usage([event("e1", input_tokens=4499999, output_tokens=0)],
                                    allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(at["decision"], "block")
        self.assertEqual(below["decision"], "warn")

    def test_missing_allowance_blocks(self):
        out = rec.reconcile_usage([event("e1")], allowance=None, now=NOW)
        self.assertEqual(out["decision"], "block")
        self.assertEqual(out["reasons"], ["allowance_missing"])

    def test_unknown_total_blocks(self):
        out = rec.reconcile_usage([event("e1")], allowance=allowance(total_allowance=None), now=NOW)
        self.assertIn("allowance_unknown", out["reasons"])
        self.assertEqual(out["decision"], "block")

    def test_unknown_source_blocks(self):
        out = rec.reconcile_usage([event("e1")], allowance=allowance(source="unknown"), now=NOW)
        self.assertIn("allowance_unverified_source", out["reasons"])

    def test_stale_allowance_blocks(self):
        out = rec.reconcile_usage([event("e1")], allowance=REGISTRY["allowance"],
                                  now="2026-12-05T09:00:01Z")
        self.assertIn("allowance_stale", out["reasons"])

    def test_closed_window_blocks(self):
        out = rec.reconcile_usage([event("e1")], allowance=REGISTRY["allowance"],
                                  now="2026-12-08T00:00:00Z")
        self.assertIn("window_closed", out["reasons"])

    def test_burn_rate_and_projection(self):
        # window starts 2026-12-01T00:00Z; now is 57 hours in, equal to the observation time (not after it)
        out = rec.reconcile_usage([event("e1", input_tokens=1000000, output_tokens=0)],
                                  allowance=REGISTRY["allowance"], now="2026-12-03T09:00:00Z")
        self.assertAlmostEqual(out["burn_rate_units_per_hour"], 1000000 / 57)
        self.assertEqual(out["decision"], "allow")
        projected = datetime.fromisoformat(out["projected_exhaustion_at"])
        self.assertGreater(projected, datetime(2026, 12, 8, tzinfo=timezone.utc))

    def test_projection_before_window_end_warns(self):
        out = rec.reconcile_usage([event("e1", input_tokens=3000000, output_tokens=0)],
                                  allowance=REGISTRY["allowance"], now="2026-12-03T09:00:00Z")
        self.assertEqual(out["utilization"], 0.6)
        self.assertEqual(out["decision"], "warn")
        self.assertEqual(out["reasons"], ["projected_exhaustion_before_window_end"])

    def test_observation_after_now_blocks(self):
        out = rec.reconcile_usage([event("e1")], allowance=REGISTRY["allowance"], now="2026-12-02T00:00:00Z")
        self.assertIn("allowance_observed_after_now", out["reasons"])
        self.assertEqual(out["decision"], "block")

    @unittest.skipUnless(jsonschema, "jsonschema not installed")
    def test_reconciliation_outputs_validate_against_schema(self):
        check_schema("usage-reconciliation", rec.reconcile_usage([event("e1")], allowance=REGISTRY["allowance"], now=NOW))
        check_schema("usage-reconciliation", rec.reconcile_usage([event("e1")], allowance=None, now=NOW))
        check_schema("usage-reconciliation", rec.reconcile_usage(
            [event("e1", input_tokens=4500000, output_tokens=0)], allowance=REGISTRY["allowance"], now=NOW))


class ClaudeRoutingTests(unittest.TestCase):
    def test_tier_maps_to_alias_with_effort(self):
        low = rec.route_claude(task(), registry=REGISTRY)
        high = rec.route_claude(task(kind="architecture"), registry=REGISTRY)
        self.assertEqual((low["alias"], low["effort"]), ("haiku", "low"))
        self.assertEqual((high["alias"], high["effort"]), ("opus", "high"))
        self.assertIsNone(high["resolved_model_id"])

    def test_critical_risk_floors_to_advanced_with_high_effort(self):
        out = rec.route_claude(task(kind="ui_component", risk="critical"), registry=REGISTRY)
        self.assertEqual((out["alias"], out["effort"]), ("opus", "high"))
        self.assertIn("risk_floor:critical->advanced", out["matched_rules"])

    def test_unsupported_alias_fails_closed(self):
        out = rec.route_claude(task(), requested_alias="gpt-like", registry=REGISTRY)
        self.assertEqual(out["decision"], "blocked")
        self.assertIsNone(out["alias"])

    def test_unsupported_current_alias_blocks(self):
        out = rec.route_claude(task(), session={"current_alias": "mystery"}, registry=REGISTRY)
        self.assertEqual(out["decision"], "blocked")

    def test_cache_invalidating_upgrade_refused_without_saving(self):
        out = rec.route_claude(task(kind="architecture"),
                               session={"current_alias": "haiku", "mid_session": True, "prompt_cache_warm": True},
                               registry=REGISTRY)
        self.assertEqual(out["decision"], "refused")
        self.assertEqual(out["alias"], "haiku")
        self.assertIn("refused_cache_invalidating_upgrade:no_saving_claim", out["matched_rules"])

    def test_upgrade_allowed_with_explicit_saving_above_rebuild_cost(self):
        claim = {"estimated_saving_usd": 2.0, "cache_rebuild_cost_usd": 0.5, "justification": "shorter task"}
        out = rec.route_claude(task(kind="architecture"),
                               session={"current_alias": "haiku", "mid_session": True,
                                        "prompt_cache_warm": True, "saving_claim": claim},
                               registry=REGISTRY)
        self.assertEqual(out["decision"], "routed")
        self.assertEqual(out["alias"], "opus")

    def test_saving_not_above_rebuild_cost_is_refused(self):
        claim = {"estimated_saving_usd": 0.5, "cache_rebuild_cost_usd": 0.5, "justification": "equal"}
        out = rec.route_claude(task(kind="architecture"),
                               session={"current_alias": "haiku", "mid_session": True,
                                        "prompt_cache_warm": True, "saving_claim": claim},
                               registry=REGISTRY)
        self.assertEqual(out["decision"], "refused")
        self.assertIn("saving_not_above_cache_rebuild_cost", " ".join(out["matched_rules"]))

    def test_upgrade_not_gated_when_cache_is_cold(self):
        out = rec.route_claude(task(kind="architecture"),
                               session={"current_alias": "haiku", "mid_session": True, "prompt_cache_warm": False},
                               registry=REGISTRY)
        self.assertEqual(out["decision"], "routed")

    def test_downgrade_is_not_gated(self):
        out = rec.route_claude(task(), session={"current_alias": "opus", "mid_session": True,
                                                "prompt_cache_warm": True}, registry=REGISTRY)
        self.assertEqual(out["decision"], "routed")
        self.assertEqual(out["alias"], "haiku")

    def test_requested_below_recommended_is_flagged(self):
        out = rec.route_claude(task(kind="architecture"), requested_alias="haiku", registry=REGISTRY)
        self.assertEqual(out["alias"], "haiku")
        self.assertIn("below_recommended_tier:opus", out["matched_rules"])

    def test_unknown_session_field_rejected(self):
        with self.assertRaises(rec.ContractError):
            rec.route_claude(task(), session={"model_id": "x"}, registry=REGISTRY)


class PromptCacheTests(unittest.TestCase):
    TTL = 300

    def analyze(self, turns, **over):
        args = {"ttl_seconds": self.TTL, "compact_at_tokens": 120000, "clear_at_tokens": 180000}
        args.update(over)
        return rec.analyze_prompt_cache(turns, **args)

    def test_first_turn_is_cold_write(self):
        out = self.analyze([turn("2026-12-03T10:00:00Z")])
        self.assertEqual(out["turns"][0]["expected"], "cold_write")
        self.assertIsNone(out["hit_ratio"])

    def test_gap_equal_to_ttl_is_a_hit(self):
        out = self.analyze([turn("2026-12-03T10:00:00Z"), turn("2026-12-03T10:05:00Z")])
        self.assertEqual(out["turns"][1]["expected"], "hit")
        self.assertEqual(out["expected_hits"], 1)

    def test_gap_over_ttl_is_idle_gap_flagged(self):
        out = self.analyze([turn("2026-12-03T10:00:00Z"), turn("2026-12-03T10:05:01Z")])
        self.assertEqual(out["turns"][1]["expected"], "miss_idle_gap")
        self.assertEqual(out["idle_gaps"], [{"after_index": 0, "gap_seconds": 301.0}])

    def test_changed_prefix_is_a_miss_even_within_ttl(self):
        out = self.analyze([turn("2026-12-03T10:00:00Z"), turn("2026-12-03T10:00:30Z", prefix="p2")])
        self.assertEqual(out["turns"][1]["expected"], "miss_prefix_changed")

    def test_recommends_clear_then_compact_then_none(self):
        clear = self.analyze([turn("2026-12-03T10:00:00Z", context=190000, prefix_tokens=1000)])
        compact = self.analyze([turn("2026-12-03T10:00:00Z", context=130000, prefix_tokens=1000)])
        none = self.analyze([turn("2026-12-03T10:00:00Z", context=1000, prefix_tokens=1000)])
        self.assertEqual(clear["recommendation"]["action"], "clear")
        self.assertEqual(compact["recommendation"]["action"], "compact")
        self.assertEqual(none["recommendation"]["action"], "none")

    def test_out_of_order_timestamps_rejected(self):
        with self.assertRaises(rec.ContractError):
            self.analyze([turn("2026-12-03T10:05:00Z"), turn("2026-12-03T10:00:00Z")])

    def test_prefix_larger_than_context_rejected(self):
        with self.assertRaises(rec.ContractError):
            self.analyze([turn("2026-12-03T10:00:00Z", prefix_tokens=5, context=4)])

    def test_advice_does_not_mutate_inputs(self):
        turns = [turn("2026-12-03T10:00:00Z"), turn("2026-12-03T10:10:00Z")]
        before = copy.deepcopy(turns)
        self.analyze(turns)
        self.assertEqual(turns, before)


class SubagentPlanTests(unittest.TestCase):
    def task(self, tid, owners="default", **over):
        if owners == "default":
            owners = [f"pkg/{tid}.py"]
        base = {"id": tid, "owner_files": owners}
        base.update(over)
        return base

    def test_disjoint_tasks_share_a_batch_up_to_cap(self):
        out = rec.plan_subagent_batches([self.task("a"), self.task("b")], max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batches"], [{"index": 0, "task_ids": ["a", "b"]}])

    def test_concurrency_cap_is_respected(self):
        tasks = [self.task(t) for t in "abcd"]
        out = rec.plan_subagent_batches(tasks, max_concurrency=2, registry=REGISTRY)
        self.assertEqual([len(b["task_ids"]) for b in out["batches"]], [2, 2])
        self.assertIn("concurrency_cap", {d["reason"] for d in out["deferrals"]})

    def test_default_cap_comes_from_claude_policy(self):
        tasks = [self.task(t) for t in "abc"]
        out = rec.plan_subagent_batches(tasks, registry=REGISTRY)
        self.assertEqual(out["max_concurrency"], 2)
        self.assertTrue(all(len(b["task_ids"]) <= 2 for b in out["batches"]))

    def test_overlapping_owner_paths_are_serialized(self):
        out = rec.plan_subagent_batches([self.task("a", ["src/ui"]), self.task("b", ["src/ui/Button.tsx"])],
                                        max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batch_count"], 2)
        self.assertEqual(out["deferrals"][0]["reason"], "owner_path_overlap")

    def test_parent_child_paths_overlap(self):
        out = rec.plan_subagent_batches([self.task("parent", ["src"]), self.task("child", ["src/ui/x.ts"])],
                                        max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batch_count"], 2)

    def test_sibling_name_prefix_does_not_overlap(self):
        out = rec.plan_subagent_batches([self.task("a", ["src/ui"]), self.task("b", ["src/uikit"])],
                                        max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batch_count"], 1)

    def test_shared_read_tasks_may_overlap(self):
        out = rec.plan_subagent_batches([self.task("a", ["docs"], access="shared_read"),
                                         self.task("b", ["docs/x.md"], access="shared_read")],
                                        max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batch_count"], 1)

    def test_shared_side_effect_serializes(self):
        out = rec.plan_subagent_batches([self.task("a", side_effects=["lockfile"]),
                                         self.task("b", side_effects=["lockfile"])],
                                        max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batch_count"], 2)
        self.assertEqual(out["deferrals"][0]["reason"], "side_effect:lockfile")

    def test_distinct_side_effects_can_run_together(self):
        out = rec.plan_subagent_batches([self.task("a", side_effects=["port:3000"]),
                                         self.task("b", side_effects=["port:3001"])],
                                        max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batch_count"], 1)

    def test_unknown_ownership_runs_alone_empty_or_null(self):
        for unknown in ([], None):
            out = rec.plan_subagent_batches([self.task("u", owners=unknown), self.task("b")],
                                            max_concurrency=3, registry=REGISTRY)
            self.assertEqual(out["batches"][0]["task_ids"], ["u"])
            self.assertEqual(out["deferrals"][0]["reason"], "unknown_ownership")

    def test_depends_on_is_rejected_not_ordered(self):
        with self.assertRaises(rec.ContractError):
            rec.plan_subagent_batches([self.task("a", depends_on=["b"]), self.task("b")], registry=REGISTRY)

    def test_concurrency_bounds_enforced(self):
        for bad in (0, 4, True):
            with self.assertRaises(rec.ContractError):
                rec.plan_subagent_batches([self.task("a")], max_concurrency=bad, registry=REGISTRY)

    def test_path_traversal_rejected(self):
        with self.assertRaises(rec.ContractError):
            rec.plan_subagent_batches([self.task("a", ["../etc"])], registry=REGISTRY)

    def test_duplicate_task_ids_rejected(self):
        with self.assertRaises(rec.ContractError):
            rec.plan_subagent_batches([self.task("a"), self.task("a", ["other.py"])], registry=REGISTRY)

    def test_every_task_placed_exactly_once_and_deterministic(self):
        tasks = [self.task("a", ["src"]), self.task("b", ["src/x"]), self.task("c", ["lib"]),
                 self.task("d", None), self.task("e", ["lib/y"], side_effects=["port:1"])]
        first = rec.plan_subagent_batches(tasks, max_concurrency=2, registry=REGISTRY)
        self.assertEqual(first, rec.plan_subagent_batches(tasks, max_concurrency=2, registry=REGISTRY))
        placed = [tid for b in first["batches"] for tid in b["task_ids"]]
        self.assertEqual(sorted(placed), sorted(t["id"] for t in tasks))

    @unittest.skipUnless(jsonschema, "jsonschema not installed")
    def test_batch_plan_validates_against_schema(self):
        out = rec.plan_subagent_batches([self.task("a", ["src"]), self.task("b", ["src/x"])], registry=REGISTRY)
        check_schema("subagent-batch-plan", out)


class ReviewRegressionTests(unittest.TestCase):
    # Regression tests for the independent review of 6dbe4c0. Each fails before its fix.

    # defect 1: risk floor is enforced for requested aliases
    def test_requested_alias_below_risk_floor_is_blocked(self):
        out = rec.route_claude(task(kind="architecture", risk="high"), requested_alias="haiku", registry=REGISTRY)
        self.assertEqual(out["decision"], "blocked")
        self.assertIsNone(out["alias"])
        self.assertIn("risk floor", out["explanation"])
        self.assertIn("requested_alias_below_risk_floor:haiku<advanced", out["matched_rules"])

    def test_critical_exploration_cannot_request_haiku(self):
        out = rec.route_claude(task(risk="critical"), requested_alias="haiku", registry=REGISTRY)
        self.assertEqual(out["decision"], "blocked")
        route = rec.route_task(task(risk="critical"), registry=REGISTRY)
        self.assertEqual(route["model"], "opus")

    def test_requested_alias_at_or_above_floor_is_routed(self):
        out = rec.route_claude(task(risk="critical"), requested_alias="opus", registry=REGISTRY)
        self.assertEqual((out["decision"], out["alias"]), ("routed", "opus"))

    # defect 2: owner paths are canonical and compared case-insensitively
    def test_owner_path_with_surrounding_whitespace_is_rejected(self):
        for bad in (" src/ui", "src/ui ", "src/ui/ ", "src/ ui"):
            with self.assertRaises(rec.ContractError):
                rec.plan_subagent_batches([{"id": "a", "owner_files": [bad]}], registry=REGISTRY)

    def test_owner_paths_differing_only_in_case_serialize(self):
        out = rec.plan_subagent_batches([{"id": "a", "owner_files": ["src/UI"]},
                                         {"id": "b", "owner_files": ["src/ui/Button.tsx"]}],
                                        max_concurrency=2, registry=REGISTRY)
        self.assertEqual(out["batch_count"], 2)

    # defect 3: side-effect keys are trimmed and case-insensitive
    def test_side_effect_keys_trimmed_and_casefolded_serialize(self):
        lock = rec.plan_subagent_batches([{"id": "a", "owner_files": ["x.py"], "side_effects": ["lockfile"]},
                                          {"id": "b", "owner_files": ["y.py"], "side_effects": ["lockfile "]}],
                                         max_concurrency=2, registry=REGISTRY)
        port = rec.plan_subagent_batches([{"id": "a", "owner_files": ["x.py"], "side_effects": ["port:3000"]},
                                          {"id": "b", "owner_files": ["y.py"], "side_effects": ["Port:3000"]}],
                                         max_concurrency=2, registry=REGISTRY)
        self.assertEqual(lock["batch_count"], 2)
        self.assertEqual(port["batch_count"], 2)

    # defect 4: event ids are canonical and deduplicated case-insensitively
    def test_event_id_with_surrounding_whitespace_is_rejected(self):
        out = rec.reconcile_usage([event(" e1"), event("e2")], allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["rejected"], 1)
        self.assertEqual(out["counts"]["counted"], 1)

    def test_event_ids_differing_only_in_case_are_duplicates(self):
        out = rec.reconcile_usage([event("e1"), event("E1")], allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["counted"], 1)
        self.assertEqual(out["counts"]["duplicates_ignored"], 1)

    # defect 5: non-string event keys reject only that event
    def test_non_string_event_key_rejects_only_that_event(self):
        bad = event("bad")
        bad[1] = "x"
        out = rec.reconcile_usage([bad, event("ok")], allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual(out["counts"]["rejected"], 1)
        self.assertEqual(out["counts"]["counted"], 1)

    # defect 6: non-string aliases fail closed instead of raising TypeError
    def test_list_requested_alias_returns_blocked(self):
        out = rec.route_claude(task(), requested_alias=["haiku"], registry=REGISTRY)
        self.assertEqual(out["decision"], "blocked")

    def test_list_current_alias_returns_blocked(self):
        out = rec.route_claude(task(), session={"current_alias": ["haiku"]}, registry=REGISTRY)
        self.assertEqual(out["decision"], "blocked")

    # defect 7: any non-empty depends_on is rejected, including falsy non-empty-looking values
    def test_depends_on_any_non_empty_value_is_rejected(self):
        for bad in (0, False, "", "b", {"x": 1}, ["b"]):
            with self.assertRaises(rec.ContractError):
                rec.plan_subagent_batches([{"id": "a", "owner_files": ["x.py"], "depends_on": bad}],
                                          registry=REGISTRY)

    def test_depends_on_absent_null_or_empty_list_is_allowed(self):
        for ok in (None, []):
            out = rec.plan_subagent_batches([{"id": "a", "owner_files": ["x.py"], "depends_on": ok}],
                                            registry=REGISTRY)
            self.assertEqual(out["task_count"], 1)


class CoverageGapTests(unittest.TestCase):
    def test_tier_below_required_reason_for_route_task(self):
        out = rec.route_task(task(kind="architecture"), registry=REGISTRY)
        self.assertIn({"provider_id": "claude-code", "model": "haiku", "reason": "tier_below_required"},
                      out["rejected_candidates"])

    def test_upgrade_guard_needs_mid_session_as_well_as_warm_cache(self):
        out = rec.route_claude(task(kind="architecture"),
                               session={"current_alias": "haiku", "mid_session": False, "prompt_cache_warm": True},
                               registry=REGISTRY)
        self.assertEqual((out["decision"], out["alias"]), ("routed", "opus"))

    def test_event_before_window_start_is_excluded_and_blocks(self):
        out = rec.reconcile_usage([event("early", timestamp="2026-11-30T10:00:00Z")],
                                  allowance=allowance(observed_at="2026-11-29T20:00:00Z"),
                                  now="2026-11-30T12:00:00Z")
        self.assertEqual(out["counts"]["out_of_window"], 1)
        self.assertEqual(out["counts"]["counted"], 0)
        self.assertIn("window_not_started", out["reasons"])
        self.assertEqual(out["decision"], "block")

    def test_exhausted_allowance_blocks_at_and_over_limit(self):
        at = rec.reconcile_usage([event("e1", input_tokens=5000000, output_tokens=0)],
                                 allowance=REGISTRY["allowance"], now=NOW)
        over = rec.reconcile_usage([event("e1", input_tokens=6000000, output_tokens=0)],
                                   allowance=REGISTRY["allowance"], now=NOW)
        self.assertEqual((at["decision"], at["reasons"]), ("block", ["allowance_exhausted"]))
        self.assertEqual(over["remaining_units"], -1000000)
        self.assertEqual(over["reasons"], ["allowance_exhausted"])

    def test_empty_turns_raise(self):
        with self.assertRaises(rec.ContractError):
            rec.analyze_prompt_cache([], ttl_seconds=300, compact_at_tokens=1, clear_at_tokens=2)


if __name__ == "__main__":
    unittest.main()
