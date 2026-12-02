#!/usr/bin/env python3
"""Validate synthetic P8/P7/P13 capacity adapter contracts."""
import json,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from p8_capacity_adapter import evaluate_p8_capacity,validate_capacity_evidence,validate_p7_gate
from account_entitlements import validate_snapshot
from subscription_account_capacity import load,validate_policy

def main():
 p8=load(ROOT/"tests/platform/fixtures/p8-account-entitlement-snapshot.synthetic.json")
 e=load(ROOT/"tests/platform/fixtures/subscription-capacity-evidence.synthetic.json")
 p7=load(ROOT/"tests/platform/fixtures/p7-usage-gate-decision.synthetic.json")
 policy=load(ROOT/"registry/subscription-account-capacity-policy.example.json")
 for path in [ROOT/"schemas/account-entitlement-snapshot.schema.json",ROOT/"schemas/claude-usage-gate-decision.schema.json",
              ROOT/"schemas/subscription-capacity-evidence.schema.json",ROOT/"schemas/subscription-capacity-decision.schema.json",
              ROOT/"registry/claude-plan-entitlements.json"]:
  json.loads(path.read_text(encoding="utf-8"))
 validate_policy(policy);validate_snapshot(p8);validate_capacity_evidence(e)
 validate_p7_gate(p7,policy,datetime.fromisoformat("2026-11-29T12:00:00+00:00"))
 d=evaluate_p8_capacity(p8,e,p7,policy,now="2026-11-29T12:00:00Z")
 if d["account_summary"]["workload_band"]!="balanced": raise SystemExit("verified Max tier should map to balanced workload")
 if d["capacity"]["effective_cap"]!=2 or d["capacity"]["provider_concurrency_cap"]!=2: raise SystemExit("synthetic evidence should resolve to policy ceiling two")
 if d["account_summary"]["tier_may_raise_concurrency"] or d["dispatch_authorized"]: raise SystemExit("plan tier must not increase concurrency or authorize dispatch")
 print("Validated P8 plan/auth, P7 usage authority, P13 runtime/capacity evidence and P9 dispatch boundary.")

if __name__=="__main__":main()
