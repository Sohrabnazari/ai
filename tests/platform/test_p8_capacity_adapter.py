#!/usr/bin/env python3
"""P8/P7/P13 source-alignment regression tests."""
import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from p8_capacity_adapter import evaluate_p8_capacity,build_ephemeral_snapshot
from subscription_account_capacity import ContractError,load

class AdapterTests(unittest.TestCase):
 def setUp(self):
  self.p8=load(ROOT/"tests/platform/fixtures/p8-account-entitlement-snapshot.synthetic.json")
  self.e=load(ROOT/"tests/platform/fixtures/subscription-capacity-evidence.synthetic.json")
  self.p7=load(ROOT/"tests/platform/fixtures/p7-usage-gate-decision.synthetic.json")
  self.policy=load(ROOT/"registry/subscription-account-capacity-policy.example.json")
  self.now="2026-11-29T12:00:00Z"
 def run_eval(self,p8=None,e=None,p7=None):
  return evaluate_p8_capacity(p8 or self.p8,e or self.e,p7 or self.p7,self.policy,now=self.now)
 def test_p8_plan_auth_and_p7_usage_are_the_only_sources(self):
  d=self.run_eval()
  self.assertEqual(d["account_summary"]["plan"]["tier_id"],"max")
  self.assertEqual(d["account_summary"]["authentication_state"],"authenticated")
  self.assertEqual(d["account_summary"]["usage_state"],"available")
  self.assertEqual(d["account_summary"]["workload_band"],"balanced")
  self.assertEqual(d["p8_snapshot_id"],self.p8["snapshot_id"])
  self.assertEqual(d["p7_usage_decision_id"],self.p7["decision_id"])
 def test_premium_selects_workload_not_concurrency(self):
  d=self.run_eval()
  self.assertEqual(d["capacity"]["provider_concurrency_cap"],2)
  self.assertEqual(d["capacity"]["effective_cap"],2)
  self.assertFalse(d["account_summary"]["tier_may_raise_concurrency"])
  self.assertFalse(d["dispatch_authorized"])
 def test_unpublished_provider_cap_uses_policy_ceiling(self):
  d=self.run_eval()
  self.assertEqual(d["account_summary"]["provider_concurrency_cap_source"],"policy_ceiling")
  self.assertIn("provider_concurrency_limit_not_published_policy_cap_used",d["reason_codes"])
 def test_verified_provider_cap_can_only_reduce(self):
  e=copy.deepcopy(self.e);e["provider_concurrency"]={"state":"verified","max_sessions":1,"source":"official_provider_documentation","observed_at":"2026-11-29T11:58:00Z"}
  d=self.run_eval(e=e)
  self.assertEqual(d["capacity"]["provider_concurrency_cap"],1)
  self.assertEqual(d["capacity"]["effective_cap"],1)
 def test_near_limit_reduces_usage_cap(self):
  p7=copy.deepcopy(self.p7);p7["decision"]="pause";p7["reason"]="near_limit";p7["usage_signal"]["state"]="near_limit"
  d=self.run_eval(p7=p7)
  self.assertEqual(d["capacity"]["usage_cap"],1)
  self.assertEqual(d["capacity"]["effective_cap"],1)
 def test_limit_reached_stops_capacity(self):
  p7=copy.deepcopy(self.p7);p7["decision"]="pause";p7["reason"]="authoritative_limit_reached"
  p7["usage_signal"].update({"state":"limit_reached","observed_remaining_units":0})
  d=self.run_eval(p7=p7)
  self.assertEqual(d["capacity"]["usage_cap"],0)
  self.assertFalse(d["eligible"])
 def test_unknown_usage_fails_closed(self):
  p7=copy.deepcopy(self.p7);p7["decision"]="needs_human";p7["reason"]="usage_signal_unknown"
  p7["usage_signal"].update({"state":"unknown","source":"unknown","confidence":"unknown","availability":"not_reported"})
  d=self.run_eval(p7=p7)
  self.assertEqual(d["capacity"]["usage_cap"],0)
  self.assertFalse(d["eligible"])
 def test_stale_p7_gate_rejected(self):
  p7=copy.deepcopy(self.p7);p7["evaluated_at"]="2026-11-29T10:00:00Z"
  with self.assertRaises(ContractError): self.run_eval(p7=p7)
 def test_operator_asserted_plan_does_not_scale(self):
  p8=copy.deepcopy(self.p8);p8["plan"].update({"confidence":"operator_asserted","evidence_source":"operator_assertion"})
  d=self.run_eval(p8=p8)
  self.assertFalse(d["eligible"]);self.assertEqual(d["capacity"]["effective_cap"],0)
 def test_unknown_auth_does_not_scale(self):
  p8=copy.deepcopy(self.p8);p8["authentication"].update({"state":"unknown","confidence":"unknown"})
  d=self.run_eval(p8=p8)
  self.assertFalse(d["eligible"]);self.assertEqual(d["capacity"]["effective_cap"],0)
 def test_plan_tier_changes_workload_band_not_cap(self):
  p8=copy.deepcopy(self.p8);p8["plan"].update({"tier":"pro","label":"Synthetic Pro"})
  d=self.run_eval(p8=p8)
  self.assertEqual(d["account_summary"]["workload_band"],"bounded")
  self.assertEqual(d["capacity"]["provider_concurrency_cap"],2)
 def test_p8_usage_is_ignored_in_favor_of_p7(self):
  p8=copy.deepcopy(self.p8);p8["usage"].update({"state":"limit_reached","source":"provider_account_api","confidence":"authoritative"})
  d=self.run_eval(p8=p8)
  self.assertEqual(d["account_summary"]["usage_state"],"available")
 def test_account_ref_and_provider_must_match(self):
  e=copy.deepcopy(self.e);e["account_ref"]="other-slot"
  with self.assertRaises(ContractError): build_ephemeral_snapshot(self.p8,e,self.p7)
  e=copy.deepcopy(self.e);e["provider"]="grok-cli"
  with self.assertRaises(ContractError): build_ephemeral_snapshot(self.p8,e,self.p7)
 def test_api_billing_is_not_a_subscription_fallback(self):
  p8=copy.deepcopy(self.p8);p8["billing_mode"]="api";p8["authentication"]["method"]="provider_api"
  with self.assertRaises(ContractError): build_ephemeral_snapshot(p8,self.e,self.p7)
 def test_capacity_never_authorizes_dispatch(self):
  d=self.run_eval()
  self.assertFalse(d["dispatch_authorized"])
  self.assertEqual(d["dispatch_gate_owner"],"phase12-p9-entitlement-dispatch")

if __name__=="__main__": unittest.main(verbosity=2)
