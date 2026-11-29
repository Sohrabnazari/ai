#!/usr/bin/env python3
"""Validate redacted Claude account entitlement evidence and make fail-closed decisions."""
from __future__ import annotations
import argparse, json, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHA256 = re.compile(r"^[a-f0-9]{64}$")
PLANS = {"free","pro","max","ultra","team","enterprise","console","unknown"}
MODES = {"claude_subscription","api_key","third_party_provider","unknown"}
PLAN_SOURCES = {"claude_account_settings","claude_code_status","organization_admin","operator_attestation","unknown"}
STATES = {"eligible","ineligible","unknown"}
SOURCES = {"claude_account_settings","claude_code_status","organization_admin","runtime_probe","operator_attestation","unknown"}
PRIVACY = {"credentials_saved":False,"raw_account_identifiers_saved":False,"usage_amounts_saved":False,"raw_cli_output_saved":False}

class EntitlementError(ValueError): pass

def require(ok, message):
    if not ok: raise EntitlementError(message)

def parse_time(value):
    require(isinstance(value,str),"Timestamp must be a string.")
    try: parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise EntitlementError("Timestamp must be ISO-8601.") from exc
    require(parsed.tzinfo is not None,"Timestamp must include a timezone.")
    return parsed.astimezone(timezone.utc)

def validate(data):
    required={"schema_version","provider","account_mode","plan_tier","plan_verified","plan_source","observed_at","capabilities","privacy"}
    allowed=required|{"account_ref_sha256"}
    require(isinstance(data,dict) and required<=set(data) and set(data)<=allowed,"Account evidence fields do not match the contract.")
    require(data["schema_version"]=="1.0.0" and data["provider"]=="anthropic","Unsupported entitlement evidence version/provider.")
    require(data["account_mode"] in MODES and data["plan_tier"] in PLANS,"Unknown account mode or plan tier.")
    require(isinstance(data["plan_verified"],bool) and data["plan_source"] in PLAN_SOURCES,"Invalid plan verification metadata.")
    parse_time(data["observed_at"])
    if data.get("account_ref_sha256") is not None: require(SHA256.fullmatch(data["account_ref_sha256"]) is not None,"Account reference must be a SHA-256 digest.")
    require(isinstance(data["capabilities"],list),"Capabilities must be an array.")
    names=set()
    for item in data["capabilities"]:
        fields={"name","state","evidence_source","observed_at","verified"}
        require(isinstance(item,dict) and fields<=set(item) and set(item)<=fields|{"expires_at"},"Capability fields do not match the contract.")
        name=item["name"]
        require(isinstance(name,str) and re.fullmatch(r"[a-z][a-z0-9_]{1,63}",name),"Invalid capability name.")
        require(name not in names,"Duplicate capability evidence.")
        names.add(name)
        require(item["state"] in STATES and item["evidence_source"] in SOURCES,"Invalid capability state/source.")
        require(isinstance(item["verified"],bool),"Capability verified must be boolean.")
        observed=parse_time(item["observed_at"])
        if item.get("expires_at") is not None: require(parse_time(item["expires_at"])>=observed,"Capability expiry cannot precede observation.")
    require(data["privacy"]==PRIVACY,"Privacy flags must prove no secrets, raw IDs, usage amounts or raw CLI output are stored.")
    if data["plan_tier"]=="unknown": require(not data["plan_verified"] and data["plan_source"]=="unknown","Unknown plan cannot be marked verified.")
    if data["plan_verified"]: require(data["plan_tier"]!="unknown" and data["plan_source"]!="unknown","Verified plan requires known tier and source.")

def decide(data, capability_name, now=None, max_age_hours=168):
    validate(data); now=now or datetime.now(timezone.utc)
    require(max_age_hours>0,"Maximum evidence age must be positive.")
    age=now-parse_time(data["observed_at"])
    if age<timedelta(minutes=-5): return {"decision":"needs_human","reason":"account_evidence_from_future","capability":capability_name}
    if age>timedelta(hours=max_age_hours): return {"decision":"needs_human","reason":"account_evidence_stale","capability":capability_name}
    if data["account_mode"]!="claude_subscription": return {"decision":"deny","reason":"claude_subscription_auth_required","capability":capability_name}
    if not data["plan_verified"] or data["plan_tier"]=="unknown": return {"decision":"needs_human","reason":"plan_not_verified","capability":capability_name}
    matches=[x for x in data["capabilities"] if x["name"]==capability_name]
    if not matches: return {"decision":"needs_human","reason":"capability_not_observed","capability":capability_name}
    item=matches[0]; observed=parse_time(item["observed_at"])
    if now-observed>timedelta(hours=max_age_hours): return {"decision":"needs_human","reason":"capability_evidence_stale","capability":capability_name}
    if item.get("expires_at") and now>parse_time(item["expires_at"]): return {"decision":"needs_human","reason":"capability_evidence_expired","capability":capability_name}
    if not item["verified"] or item["state"]=="unknown": return {"decision":"needs_human","reason":"capability_not_verified","capability":capability_name}
    if item["state"]=="ineligible": return {"decision":"deny","reason":"capability_not_included_or_disabled","capability":capability_name}
    return {"decision":"eligible","reason":"current_verified_subscription_entitlement","capability":capability_name,"plan_tier":data["plan_tier"],"account_mode":data["account_mode"],"evidence_observed_at":data["observed_at"]}

def load(path): return json.loads(Path(path).read_text(encoding="utf-8"))

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest="command",required=True)
    for name in ("validate","report","decide"):
        cmd=sub.add_parser(name); cmd.add_argument("snapshot",type=Path)
    sub.choices["decide"].add_argument("--capability",required=True)
    sub.choices["decide"].add_argument("--max-age-hours",type=int,default=168)
    args=parser.parse_args(argv)
    try:
        data=load(args.snapshot); validate(data)
        if args.command=="validate": result={"valid":True,"plan_tier":data["plan_tier"],"capability_count":len(data["capabilities"])}
        elif args.command=="report":
            result={"provider":data["provider"],"account_mode":data["account_mode"],"plan_tier":data["plan_tier"],"plan_verified":data["plan_verified"],"plan_source":data["plan_source"],"capabilities":{x["name"]:{"state":x["state"],"verified":x["verified"]} for x in data["capabilities"]},"observed_at":data["observed_at"],"usage_allowance":"not_collected"}
        else: result=decide(data,args.capability,max_age_hours=args.max_age_hours)
        print(json.dumps(result,indent=2)); return 0 if result.get("decision")!="deny" else 3
    except (OSError,json.JSONDecodeError,EntitlementError) as exc:
        print("ERROR: "+str(exc),file=sys.stderr); return 2

if __name__=="__main__": raise SystemExit(main())
