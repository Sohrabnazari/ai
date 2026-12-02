#!/usr/bin/env python3
"""Validate Personal Visibility schemas, fixtures, and publication safety gates."""
from __future__ import annotations
import json, re
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SCHEMAS=ROOT/"schemas"
FIXTURES=ROOT/"tests"/"platform"/"fixtures"
def fail(message): raise SystemExit("personal visibility validation failed: "+message)
def load(path):
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as error: fail(f"cannot load {path.relative_to(ROOT)}: {error}")
def validate(value,schema,path="$"):
    expected=schema.get("type")
    checks={"object":lambda x:isinstance(x,dict),"array":lambda x:isinstance(x,list),"string":lambda x:isinstance(x,str),"integer":lambda x:isinstance(x,int) and not isinstance(x,bool),"number":lambda x:isinstance(x,(int,float)) and not isinstance(x,bool),"boolean":lambda x:isinstance(x,bool)}
    if expected and not checks[expected](value): raise ValueError(f"{path}: expected {expected}")
    if "enum" in schema and value not in schema["enum"]: raise ValueError(f"{path}: invalid enum value {value!r}")
    if isinstance(value,str):
        if len(value)<schema.get("minLength",0) or len(value)>schema.get("maxLength",float("inf")): raise ValueError(f"{path}: string length out of range")
        if "pattern" in schema and not re.search(schema["pattern"],value): raise ValueError(f"{path}: pattern mismatch")
        if schema.get("format")=="date-time": datetime.fromisoformat(value.replace("Z","+00:00"))
    if isinstance(value,(int,float)) and not isinstance(value,bool):
        if value<schema.get("minimum",float("-inf")) or value>schema.get("maximum",float("inf")): raise ValueError(f"{path}: number out of range")
    if isinstance(value,list):
        if len(value)<schema.get("minItems",0): raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(x,sort_keys=True) for x in value})!=len(value): raise ValueError(f"{path}: duplicate items")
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
def fixture(name,schema_name):
    value=load(FIXTURES/name); schema=load(SCHEMAS/schema_name)
    if schema.get("$schema")!="https://json-schema.org/draft/2020-12/schema": fail(f"{schema_name}: expected Draft 2020-12")
    try: validate(value,schema,name)
    except (ValueError,TypeError,KeyError,OverflowError) as error: fail(f"{name}: {error}")
    return value
def main():
    content=fixture("social-content.json","social-content.schema.json")
    audit=fixture("social-account-audit.json","social-account-audit.schema.json")
    if content["status"] in {"approved","scheduled","published"} and content["review"]["state"]!="approved": fail("approved/scheduled/published content requires approved review")
    if content["status"]=="published" and not (content.get("published_at") and content.get("platform_post_ref")): fail("published content requires published_at and platform_post_ref")
    if content["review"]["state"]=="approved" and not content["review"].get("approved_payload_sha256"): fail("approved content requires immutable payload hash")
    if audit["baseline_state"]=="not_connected" and audit["metrics"]: fail("not_connected audit cannot claim measured metrics")
    if audit["baseline_state"]=="captured" and not audit.get("source"): fail("captured audit requires source")
    forbidden={"token","access_token","password","cookie","secret"}
    if forbidden.intersection(k.lower() for k in content): fail("content fixture must not contain credentials")
    if forbidden.intersection(k.lower() for k in audit): fail("audit fixture must not contain credentials")
    print("Validated Personal Visibility content and account-audit fixtures, provenance fields, and approval gates.")
if __name__=="__main__": main()
