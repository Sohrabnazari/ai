#!/usr/bin/env python3
"""Validate Phase 11 Claude subscription routing and telemetry contracts."""
from __future__ import annotations
import json, re
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT=Path(__file__).resolve().parents[2]
SCHEMAS=ROOT/"schemas"
FIXTURES=ROOT/"tests"/"platform"/"fixtures"

def fail(message: str)->None:
    raise SystemExit(f"Claude orchestration validation failed: {message}")

def load(path: Path)->Any:
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as error: fail(f"cannot load {path.relative_to(ROOT)}: {error}")

def validate(value: Any,schema: dict[str,Any],path: str="$")->None:
    types={"object":lambda x:isinstance(x,dict),"array":lambda x:isinstance(x,list),"string":lambda x:isinstance(x,str),"integer":lambda x:isinstance(x,int) and not isinstance(x,bool),"number":lambda x:isinstance(x,(int,float)) and not isinstance(x,bool),"boolean":lambda x:isinstance(x,bool)}
    kind=schema.get("type")
    if kind and not types[kind](value): raise ValueError(f"{path}: expected {kind}")
    if "const" in schema and value!=schema["const"]: raise ValueError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]: raise ValueError(f"{path}: invalid enum {value!r}")
    if isinstance(value,str):
        if len(value)<schema.get("minLength",0) or len(value)>schema.get("maxLength",float("inf")): raise ValueError(f"{path}: invalid string length")
        if "pattern" in schema and not re.search(schema["pattern"],value): raise ValueError(f"{path}: pattern mismatch")
        if schema.get("format")=="date-time": datetime.fromisoformat(value.replace("Z","+00:00"))
    if isinstance(value,(int,float)) and not isinstance(value,bool):
        if value<schema.get("minimum",float("-inf")) or value>schema.get("maximum",float("inf")): raise ValueError(f"{path}: out of range")
    if isinstance(value,list):
        if len(value)<schema.get("minItems",0): raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len(value)!=len({json.dumps(x,sort_keys=True) for x in value}): raise ValueError(f"{path}: duplicate items")
        for i,item in enumerate(value):
            if "items" in schema: validate(item,schema["items"],f"{path}[{i}]")
    if isinstance(value,dict):
        missing=set(schema.get("required",[]))-set(value)
        if missing: raise ValueError(f"{path}: missing {sorted(missing)}")
        props=schema.get("properties",{})
        if schema.get("additionalProperties") is False:
            extra=set(value)-set(props)
            if extra: raise ValueError(f"{path}: unexpected {sorted(extra)}")
        for key,item in value.items():
            if key in props: validate(item,props[key],f"{path}.{key}")

def fixture(name: str,schema_name: str)->dict[str,Any]:
    value=load(FIXTURES/name); schema=load(SCHEMAS/schema_name)
    if schema.get("$schema")!="https://json-schema.org/draft/2020-12/schema": fail(f"{schema_name}: wrong JSON Schema draft")
    try: validate(value,schema,name)
    except (ValueError,TypeError,OverflowError) as error: fail(f"{name}: {error}")
    return value

def main()->None:
    policy=fixture("claude-routing-policy.json","claude-routing-policy.schema.json")
    runtime=fixture("claude-runtime-capabilities.json","claude-runtime-capabilities.schema.json")
    event=fixture("agent-usage-event.json","agent-usage-event.schema.json")
    if policy["provider"]!="claude-code" or policy["execution_mode"]!="subscription": fail("policy must be Claude subscription-only")
    auth=policy["authentication"]
    if auth["method"]!="claude_subscription" or auth["api_key_fallback"] or auth["external_provider_fallback"]: fail("API/external fallback must be disabled")
    if {x["alias"] for x in policy["models"]}!={"haiku","sonnet","opus"}: fail("only reviewed Claude aliases are allowed")
    if any(not x["requires_runtime_verification"] for x in policy["models"]): fail("model aliases must require runtime verification")
    if policy["safety"]["max_concurrent_workers"]>2: fail("initial concurrency cannot exceed two")
    if not policy["safety"]["require_human_merge_approval"] or policy["safety"]["allow_autonomous_production_release"]: fail("human merge and production safety gates are mandatory")
    if not policy["escalation"]["classify_failure_before_escalation"] or policy["escalation"]["escalate_environment_failures"]: fail("classify failures before escalating")
    if policy["optimization"]["target_token_reduction_per_success"]!=0.25 or not policy["optimization"]["target_is_hypothesis"]: fail("25% target must remain a hypothesis")
    if runtime["authentication"]["status"]=="verified" and (runtime["authentication"]["method"]!="claude_subscription" or runtime["authentication"]["api_key_detected"]): fail("verified runtime must prove subscription auth and no API key")
    if event["billing_mode"]!="subscription" or event["provider"]!="claude-code": fail("usage event must be Claude subscription-attributed")
    if event.get("api_equivalent_estimate",{}).get("is_subscription_charge") is True: fail("API-equivalent estimate is not a subscription charge")
    if event["subscription_usage"]["availability"]!="available" and ("used_units" in event["subscription_usage"] or "remaining_units" in event["subscription_usage"]): fail("quota values require an authoritative available source")
    if event["measurement_source"]=="claude_code_session" and event.get("measurement_confidence")=="authoritative": fail("session token telemetry cannot claim authoritative account quota")
    for mutate,reason in [(lambda x:x["authentication"].update(api_key_fallback=True),"API-key fallback"),(lambda x:x["safety"].update(max_concurrent_workers=3),"worker concurrency")]:
        bad=json.loads(json.dumps(policy)); mutate(bad)
        try: validate(bad,load(SCHEMAS/"claude-routing-policy.schema.json"))
        except ValueError: continue
        fail(f"{reason} regression was not rejected")
    print("Validated Phase 11 routing policy, runtime snapshot, usage event, billing boundary, and safety regressions.")

if __name__=="__main__": main()
