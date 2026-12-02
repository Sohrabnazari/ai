#!/usr/bin/env python3
"""Evaluate one run-scoped capacity decision from P8 account, P7 usage and P13 evidence."""
from __future__ import annotations
import argparse,json,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from account_entitlements import validate_snapshot as validate_p8_snapshot
from subscription_account_capacity import ContractError,evaluate_account,load,timestamp,validate_decision,validate_policy,write_private_json

def require(ok,message):
    if not ok: raise ContractError(message)

def validate_capacity_evidence(e):
    require(e.get("schema_version")=="1.0.0","unsupported capacity evidence schema")
    require(e.get("provider")=="claude-code","P8/P7 adapter is Claude-only until a provider-neutral P7 usage gate exists")
    require(isinstance(e.get("account_ref"),str) and e["account_ref"],"opaque account_ref required")
    require(isinstance(e.get("operator_enabled"),bool),"operator_enabled must be boolean")
    timestamp(e.get("observed_at"))
    r=e.get("runtime",{})
    require(r.get("probe_state") in {"passed","failed","not_run"},"invalid runtime probe state")
    require(isinstance(r.get("tested_max_concurrent_sessions"),int) and 0<=r["tested_max_concurrent_sessions"]<=8,"invalid runtime cap")
    timestamp(r.get("observed_at"))
    c=e.get("provider_concurrency",{})
    require(c.get("state") in {"verified","not_published","unknown"},"invalid provider concurrency state")
    require(isinstance(c.get("max_sessions"),int) and 0<=c["max_sessions"]<=8,"invalid provider concurrency cap")
    timestamp(c.get("observed_at"))
    if c["state"]=="verified":
        require(c["max_sessions"]>0 and c["source"] in {"official_provider_documentation","official_entitlement_source"},"verified provider cap requires official evidence")
    else:
        require(c["max_sessions"]==0 and c["source"]==c["state"],"unknown/unpublished provider cap must remain zero")
    require(isinstance(e.get("operator_max_sessions"),int) and 1<=e["operator_max_sessions"]<=8,"invalid operator cap")
    require(e.get("privacy")=={"credentials_exported":False,"account_identifiers_exported":False,"raw_runtime_output_saved":False},"capacity evidence privacy guarantees must be false")
    forbidden={"email","account_email","provider_account_id","user_id","api_key","access_token","refresh_token","cookie","session_id"}
    def scan(v):
        if isinstance(v,dict):
            for k,x in v.items():
                require(k.lower() not in forbidden,f"private field prohibited: {k}")
                scan(x)
        elif isinstance(v,list):
            for x in v: scan(x)
    scan(e)

def validate_p7_gate(g,policy,now):
    require(g.get("schema_version")=="1.0.0","unsupported P7 usage gate schema")
    require(g.get("decision") in {"continue","pause","needs_human","stop"},"invalid P7 decision")
    s=g.get("usage_signal",{})
    require(s.get("state") in {"available","near_limit","limit_reached","unknown","unavailable"},"invalid P7 usage state")
    require(s.get("source") in {"account_usage_source","claude_code_session","claude_code_hook","manual_import","unknown"},"invalid P7 usage source")
    require(s.get("confidence") in {"authoritative","observed","estimated","unknown"},"invalid P7 confidence")
    require(s.get("availability") in {"available","not_reported","unavailable"},"invalid P7 availability")
    age=policy["discovery"]["stale_observation_minutes"]*60
    for stamp in (g.get("evaluated_at"),s.get("observed_at")):
        delta=(now-timestamp(stamp)).total_seconds()
        require(0<=delta<=age,"P7 usage gate or observation is stale/future-dated")
    ps=g.get("policy_snapshot",{})
    require(isinstance(ps.get("max_concurrent_sessions"),int) and 1<=ps["max_concurrent_sessions"]<=policy["capacity"]["max_global_sessions_until_live_validation"],"P7 concurrency policy exceeds P13 global cap")
    require(isinstance(ps.get("max_retries_per_run"),int) and ps["max_retries_per_run"]>=0,"invalid P7 retry policy")
    require(g.get("reason") in {"authoritative_allowance_available","near_limit","authoritative_limit_reached","usage_signal_unknown","usage_signal_unavailable","measurement_not_authoritative","policy_boundary","operator_request"},"invalid P7 reason code")
    require(ps.get("api_fallback_allowed") is False and ps.get("external_provider_fallback_allowed") is False,"P7 fallback must remain disabled")
    require(ps.get("automatic_resume_after_limit") is False and ps.get("human_approval_after_limit") is True,"P7 recovery approval boundary violated")
    if g["decision"]=="continue":
        require(g["reason"]=="authoritative_allowance_available","P7 continue reason mismatch")
        require(s["state"]=="available" and s["source"] in {"account_usage_source","claude_code_session","claude_code_hook"} and s["confidence"]=="authoritative" and s["availability"]=="available","P7 continue requires fresh authoritative usage")
    if g["decision"]=="pause":
        require(g["reason"] in {"near_limit","authoritative_limit_reached"},"P7 pause reason mismatch")
        require(s["state"] in {"near_limit","limit_reached"},"P7 pause requires a limit signal")

def p13_provider(provider):
    mapping={"claude_code":"claude-code"}
    if provider not in mapping: raise ContractError(f"P13 capacity does not yet support P8 provider {provider}")
    return mapping[provider]

def p13_plan_source(source):
    return {"provider_account_api":"official_entitlement_source","provider_cli":"provider_cli","operator_assertion":"operator_attestation","manual_import":"operator_attestation","unknown":"unknown"}.get(source,"unknown")

def p13_auth_source(method,confidence):
    if confidence=="operator_asserted": return "operator_attestation"
    return {"native_subscription":"native_cli_status","provider_api":"official_account_source","managed_workspace":"official_account_source","local_runtime":"native_cli_status","unknown":"unknown"}.get(method,"unknown")

def p13_usage(g):
    s=g["usage_signal"]
    if g["decision"] in {"needs_human","stop"} and s["state"]!="limit_reached":
        return {"state":"unavailable" if s["availability"]=="unavailable" else "unknown","source":"unknown","confidence":"unknown","availability":s["availability"],"observed_at":s["observed_at"]}
    source={"account_usage_source":"account_usage_source","claude_code_session":"provider_cli","claude_code_hook":"provider_cli","manual_import":"manual_import","unknown":"unknown"}[s["source"]]
    return {"state":s["state"],"source":source,"confidence":s["confidence"],"availability":s["availability"],"observed_at":s["observed_at"]}

def build_ephemeral_snapshot(p8,e,p7):
    validate_p8_snapshot(p8)
    validate_capacity_evidence(e)
    require(p8["account_ref"]==e["account_ref"],"P8 and P13 account_ref mismatch")
    provider=p13_provider(p8["provider"])
    require(e["provider"]==provider,"P8 and P13 provider mismatch")
    require(p8["billing_mode"]=="subscription","API/managed billing is not eligible for this subscription capacity path")
    plan=p8["plan"];auth=p8["authentication"]
    plan_source=p13_plan_source(plan["evidence_source"])
    verification="verified" if plan["confidence"] in {"authoritative","observed"} and plan_source in {"official_entitlement_source","provider_cli"} else ("operator_attested" if plan["confidence"]=="operator_asserted" else "unknown")
    auth_source=p13_auth_source(auth["method"],auth["confidence"])
    sub_state={"active":"active","trial":"active","expired":"expired","cancelled":"suspended","unknown":"unknown"}.get(plan["status"],"unknown")
    concurrency=e["provider_concurrency"];cap_verified=concurrency["state"]=="verified"
    cap_source=concurrency["source"] if cap_verified else concurrency["state"]
    auth_time=auth.get("verified_at") or p8["captured_at"]
    plan_time=plan.get("verified_at") or p8["captured_at"]
    stamps=[p8["captured_at"],e["observed_at"],e["runtime"]["observed_at"],concurrency["observed_at"],p7["evaluated_at"],p7["usage_signal"]["observed_at"],auth_time,plan_time]
    observed=min(stamps,key=timestamp)
    account={
      "account_ref":p8["account_ref"],"provider":provider,
      "enabled":e["operator_enabled"] and p8["account_state"]=="available",
      "authentication":{"state":auth["state"],"source":auth_source,"observed_at":auth_time},
      "subscription":{"state":sub_state,"billing_mode":"subscription","observed_at":plan_time},
      "plan":{"tier_id":plan["tier"],"tier_label":plan.get("label",plan["tier"]),"verification":verification,"source":plan_source,"catalog_version":"p8-1.0.0","observed_at":plan_time},
      "usage":p13_usage(p7),"runtime":e["runtime"],
      "limits":{"provider_tier_max_sessions":concurrency["max_sessions"],"provider_tier_cap_verified":cap_verified,"provider_tier_cap_source":cap_source,"operator_max_sessions":e["operator_max_sessions"]}
    }
    return {"schema_version":"1.0.0","snapshot_id":p8["snapshot_id"],"observed_at":observed,"discovery_status":"complete","accounts":[account],
      "privacy":{"credentials_exported":False,"account_identifiers_exported":False,"raw_usage_exports_saved":False}}

def evaluate_p8_capacity(p8,e,p7,policy,*,now=None,previous_cap=1,consecutive_authoritative_observations=0,canary_successes=0,operator_approved=False):
    validate_policy(policy)
    now=timestamp(now) if isinstance(now,str) else (now or datetime.now(timezone.utc))
    validate_p7_gate(p7,policy,now)
    ephemeral=build_ephemeral_snapshot(p8,e,p7)
    from subscription_account_capacity import evaluate_account
    result=evaluate_account(ephemeral,p8["account_ref"],policy,now=now,previous_cap=previous_cap,
        consecutive_authoritative_observations=consecutive_authoritative_observations,canary_successes=canary_successes,operator_approved=operator_approved)
    result.update({"decision_id":f"capacity-{p8['snapshot_id']}-{e['capacity_evidence_id']}","p8_snapshot_id":p8["snapshot_id"],
        "p7_usage_decision_id":p7["decision_id"],"capacity_evidence_id":e["capacity_evidence_id"],
        "dispatch_authorized":False,"dispatch_gate_owner":"phase12-p9-entitlement-dispatch"})
    validate_decision(result)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p8-snapshot",type=Path,default=ROOT/"tests/platform/fixtures/p8-account-entitlement-snapshot.synthetic.json")
    parser.add_argument("--capacity-evidence",type=Path,default=ROOT/"tests/platform/fixtures/subscription-capacity-evidence.synthetic.json")
    parser.add_argument("--p7-usage-gate",type=Path,default=ROOT/"tests/platform/fixtures/p7-usage-gate-decision.synthetic.json")
    parser.add_argument("--policy",type=Path,default=ROOT/"registry/subscription-account-capacity-policy.example.json")
    parser.add_argument("--now",default="2026-11-29T12:00:00Z")
    parser.add_argument("--previous-cap",type=int,default=1)
    parser.add_argument("--consecutive-authoritative-observations",type=int,default=0)
    parser.add_argument("--canary-successes",type=int,default=0)
    parser.add_argument("--operator-approved",action="store_true")
    parser.add_argument("--output",type=Path)
    a=parser.parse_args()
    try:
        p8=load(a.p8_snapshot);e=load(a.capacity_evidence);p7=load(a.p7_usage_gate);policy=load(a.policy)
        result=evaluate_p8_capacity(p8,e,p7,policy,now=a.now,previous_cap=a.previous_cap,
            consecutive_authoritative_observations=a.consecutive_authoritative_observations,
            canary_successes=a.canary_successes,operator_approved=a.operator_approved)
        if a.output: write_private_json(a.output,result)
        print(json.dumps(result,indent=2))
        return 0
    except (ContractError,KeyError,TypeError,ValueError,OSError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr);return 2

if __name__=="__main__": raise SystemExit(main())
