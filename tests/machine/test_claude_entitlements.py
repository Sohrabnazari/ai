#!/usr/bin/env python3
"""Regression tests for offline-first Claude entitlement evaluation."""
import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import claude_entitlements as entitlements

class ClaudeEntitlementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = json.loads((ROOT / "registry/claude-account-entitlement.example.json").read_text())
        cls.runtime = {"verified_model_tiers":["haiku","sonnet"],"subagents_verified":True,"agent_teams_verified":False}
        cls.now = datetime(2026,11,29,12,0,tzinfo=timezone.utc)

    def test_synthetic_example_is_valid(self):
        self.assertTrue(entitlements.validate_snapshot(copy.deepcopy(self.example)))

    def test_plan_entitlement_is_intersected_with_runtime_evidence(self):
        result = entitlements.evaluate(copy.deepcopy(self.example),self.runtime,self.now)
        self.assertEqual(result["decision"],"eligible")
        self.assertEqual(result["enabled_model_tiers"],["haiku","sonnet"])
        self.assertTrue(result["subagents_access"])
        self.assertFalse(result["agent_teams_access"])

    def test_expired_offline_snapshot_fails_closed(self):
        snapshot=copy.deepcopy(self.example); snapshot["expires_at"]="2026-11-29T11:59:59Z"
        result=entitlements.evaluate(snapshot,self.runtime,self.now)
        self.assertEqual(result["decision"],"needs_human")
        self.assertEqual(result["reason"],"snapshot_expired")
        self.assertEqual(result["enabled_model_tiers"],[])

    def test_snapshot_cannot_exceed_24_hour_cache_window(self):
        snapshot=copy.deepcopy(self.example); snapshot["expires_at"]="2026-11-30T00:00:01Z"
        with self.assertRaisesRegex(entitlements.EntitlementError,"24-hour"):
            entitlements.validate_snapshot(snapshot)

    def test_unknown_plan_cannot_grant_capabilities(self):
        snapshot=copy.deepcopy(self.example)
        snapshot.update({"plan_tier":"unknown","status":"unknown","source":"unknown","confidence":"unknown"})
        snapshot["entitlements"]={"claude_code_access":False,"subagents_access":False,"agent_teams_access":False,"declared_model_tiers":[]}
        self.assertEqual(entitlements.evaluate(snapshot,self.runtime,self.now)["decision"],"needs_human")

    def test_manual_plan_confirmation_never_authorizes_usage(self):
        result=entitlements.evaluate(copy.deepcopy(self.example),self.runtime,self.now)
        self.assertFalse(result["manual_confirmation_is_authoritative"])
        self.assertEqual(result["usage_gate"],"phase_12_p7_authoritative_usage_gate_required")

    def test_model_availability_must_be_runtime_verified(self):
        runtime={"verified_model_tiers":["haiku"],"subagents_verified":False,"agent_teams_verified":False}
        self.assertEqual(entitlements.evaluate(copy.deepcopy(self.example),runtime,self.now)["enabled_model_tiers"],["haiku"])

    def test_plan_tier_does_not_imply_model_availability(self):
        runtime={"verified_model_tiers":[],"subagents_verified":False,"agent_teams_verified":False}
        result=entitlements.evaluate(copy.deepcopy(self.example),runtime,self.now)
        self.assertEqual(result["decision"],"needs_human")
        self.assertEqual(result["enabled_model_tiers"],[])

    def test_private_fields_are_rejected(self):
        snapshot=copy.deepcopy(self.example); snapshot["account_id"]="private"
        with self.assertRaisesRegex(entitlements.EntitlementError,"top-level fields"):
            entitlements.validate_snapshot(snapshot)
        snapshot=copy.deepcopy(self.example); snapshot["entitlements"]["remaining_quota"]=100
        with self.assertRaisesRegex(entitlements.EntitlementError,"Entitlement fields"):
            entitlements.validate_snapshot(snapshot)

    def test_credentials_and_session_ids_are_never_recorded(self):
        snapshot=copy.deepcopy(self.example); snapshot["privacy"]["credentials_saved"]=True
        with self.assertRaisesRegex(entitlements.EntitlementError,"must not be stored"):
            entitlements.validate_snapshot(snapshot)

    def test_source_confidence_pair_is_enforced(self):
        snapshot=copy.deepcopy(self.example); snapshot["confidence"]="authoritative"
        with self.assertRaisesRegex(entitlements.EntitlementError,"Source and confidence"):
            entitlements.validate_snapshot(snapshot)

    def test_future_snapshot_fails_closed(self):
        now=datetime(2026,11,28,tzinfo=timezone.utc)
        self.assertEqual(entitlements.evaluate(copy.deepcopy(self.example),self.runtime,now)["reason"],"snapshot_from_future")

if __name__ == "__main__":
    unittest.main()
