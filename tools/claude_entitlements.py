#!/usr/bin/env python3
"""Offline validator for sanitized Claude account entitlement snapshots."""
import argparse,json,re,sys
from pathlib import Path
TIERS={"free","pro","max","ultra","team","enterprise","unknown"}
AUTH={"claude_ai_subscription","anthropic_api","third_party_provider","unknown"}
CAPS={"claude_code_cli","cloud_sessions","computer_use_cli","subagents","agent_teams","session_resume","structured_output"}
STATES={"available","unavailable","conditional","unknown","not_tested"}
EVIDENCE={"official_plan_matrix","interactive_status","local_smoke_test","organization_policy","not_observed"}
SENSITIVE={"token","access_token","refresh_token","api_key","authorization","cookie","email","account_id","user_id","session_id","oauth"}
PRIVACY_FLAGS={"credentials_stored","account_identifiers_stored","raw_evidence_stored"}
def walk(v,path="$"):
 if isinstance(v,dict):
  for k,x in v.items():
   if path=="$.privacy" and k in PRIVACY_FLAGS and x is False: continue
   if k.lower() in SENSITIVE or any(w in k.lower() for w in ("credential","secret","password")): raise ValueError("sensitive field at "+path+"."+k)
   walk(x,path+"."+k)
 elif isinstance(v,list):
  for i,x in enumerate(v): walk(x,f"{path}[{i}]")
def validate(d):
 if not isinstance(d,dict): raise ValueError("snapshot must be an object")
 walk(d)
 req={"schema_version","snapshot_id","observed_at","account_slot","provider","auth_surface","plan_tier","plan_evidence","capabilities","privacy"}
 if req-d.keys(): raise ValueError("missing required fields")
 if d["schema_version"]!="1.0.0" or d["provider"]!="claude-code": raise ValueError("unsupported version/provider")
 if d["auth_surface"] not in AUTH or d["plan_tier"] not in TIERS: raise ValueError("invalid auth or plan tier")
 if d["auth_surface"] in {"anthropic_api","third_party_provider"} and d["plan_tier"]!="unknown": raise ValueError("API/third-party auth cannot claim subscription tier")
 ev=d["plan_evidence"]
 if ev.get("source") not in {"interactive_status","account_settings_manual","organization_admin","not_observed"} or ev.get("confidence") not in {"authoritative","operator_attested","unknown"}: raise ValueError("invalid plan evidence")
 if not re.fullmatch(r"[a-f0-9]{64}",str(ev.get("evidence_digest",""))): raise ValueError("invalid evidence digest")
 if d["plan_tier"]=="unknown" and ev["confidence"]=="authoritative": raise ValueError("unknown tier cannot be authoritative")
 caps=d["capabilities"]
 if not isinstance(caps,list) or not caps: raise ValueError("capabilities must be a non-empty list")
 seen=set()
 for c in caps:
  if c.get("capability") not in CAPS or c.get("state") not in STATES or c.get("evidence") not in EVIDENCE: raise ValueError("invalid capability")
  if c["capability"] in seen: raise ValueError("duplicate capability")
  seen.add(c["capability"])
  if c["state"]=="available" and c["evidence"]=="not_observed": raise ValueError("available capability requires evidence")
  if c["state"]=="conditional" and not c.get("condition"): raise ValueError("conditional capability requires condition")
 if d["privacy"]!={"credentials_stored":False,"account_identifiers_stored":False,"raw_evidence_stored":False}: raise ValueError("privacy flags must be false")
 if d.get("policy") and d["policy"]!={"account_switching_allowed":False,"api_fallback_allowed":False,"automatic_entitlement_upgrade":False}: raise ValueError("unsafe policy")
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("snapshot",type=Path); a=p.parse_args()
 try: d=json.loads(a.snapshot.read_text()); validate(d)
 except (OSError,json.JSONDecodeError,ValueError) as e: print("invalid:",e,file=sys.stderr); return 1
 print("valid:",d["snapshot_id"],"("+d["plan_tier"]+")"); return 0
if __name__=="__main__": raise SystemExit(main())
