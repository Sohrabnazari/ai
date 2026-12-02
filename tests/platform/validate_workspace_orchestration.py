#!/usr/bin/env python3
"""Validate workspace-wide orchestration contracts and privacy invariants (stdlib only)."""
from __future__ import annotations
import copy, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry/workspace-orchestration.json"
SCHEMA = ROOT / "schemas/workspace-orchestration.schema.json"
FIXTURE = ROOT / "tests/platform/fixtures/workspace-inventory.example.json"
OVERLAY_SCHEMA = ROOT / "schemas/workspace-policy-overlay.schema.json"
OVERLAY_FIXTURE = ROOT / "tests/platform/fixtures/workspace-policy-overlay.example.json"

def fail(message):
    raise SystemExit(f"Workspace orchestration validation failed: {message}")

def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")

def validate(value, schema, path="$"):
    kind = schema.get("type")
    checks = {"object": lambda x:isinstance(x,dict), "array":lambda x:isinstance(x,list),
              "string":lambda x:isinstance(x,str), "integer":lambda x:isinstance(x,int) and not isinstance(x,bool),
              "boolean":lambda x:isinstance(x,bool)}
    if isinstance(kind,list):
        if not any(checks[t](value) if t in checks else (value is None and t=="null") for t in kind):
            raise ValueError(f"{path}: expected {kind}")
    elif kind and not checks[kind](value):
        raise ValueError(f"{path}: expected {kind}")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: invalid enum {value!r}")
    if isinstance(value,str) and "pattern" in schema and not re.fullmatch(schema["pattern"],value):
        raise ValueError(f"{path}: pattern mismatch")
    if isinstance(value,list):
        if len(value)<schema.get("minItems",0): raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len(value)!=len({json.dumps(x,sort_keys=True) for x in value}):
            raise ValueError(f"{path}: duplicate items")
        for i,item in enumerate(value):
            if "items" in schema: validate(item,schema["items"],f"{path}[{i}]")
    if isinstance(value,dict):
        missing=set(schema.get("required",[]))-set(value)
        if missing: raise ValueError(f"{path}: missing {sorted(missing)}")
        props=schema.get("properties",{})
        if schema.get("additionalProperties") is False and set(value)-set(props):
            raise ValueError(f"{path}: unexpected keys {sorted(set(value)-set(props))}")
        for key,item in value.items():
            if key in props: validate(item,props[key],f"{path}.{key}")
            elif isinstance(schema.get("additionalProperties"),dict):
                validate(item,schema["additionalProperties"],f"{path}.{key}")
    if "$ref" in schema:
        raise ValueError(f"{path}: unresolved schema reference")

def validate_schema_instance(config,schema):
    schema=copy.deepcopy(schema)
    role=schema["properties"]["agents"]["properties"]
    role["advisor"]=schema["$defs"]["agentRole"]
    role["runner"]=schema["$defs"]["agentRole"]
    validate(config,schema)

def semantic_checks(c):
    a=c["agents"]
    if a["advisor"]["alias"]!="Sol" or a["runner"]["alias"]!="Luna": fail("Sol/Luna role aliases changed")
    if a["reviewer"]["must_be_distinct_from_runner"] is not True: fail("reviewer must be independent")
    if a["advisor"]["provider_models"]["claude-code"]["model"]!="opus": fail("Claude advisor must map to Opus")
    if a["runner"]["provider_models"]["claude-code"]["model"]!="haiku": fail("Claude runner must map to Haiku")
    for role in ("advisor","runner"):
        for provider,mapping in a[role]["provider_models"].items():
            if mapping["model"] is None and mapping["selection"]!="user_configured":
                fail(f"{role}/{provider}: missing model must be user-configured")
    if c["providers"]["enable_only_when_installed"] is not True: fail("only enable detected providers")
    o=c["orchestration"]
    if o["isolation"]!="one_git_worktree_per_task" or not o["parallel_tasks_require_disjoint_write_scopes"]:
        fail("parallel work requires isolated worktrees and disjoint file ownership")
    if o["auto_merge"] or o["auto_deploy"]: fail("auto-merge/deploy is prohibited")
    k=c["knowledge"]
    if k["default_access"]!="read_only" or not k["authorization_before_retrieval"] or not k["indexing"]["allowlist_only"]:
        fail("Brain must be read-only by default, authorized before retrieval, and allowlist indexed")
    exclusions=" ".join(k["indexing"]["exclude_patterns"]).lower()
    for marker in ("**/.env","secret","credential","encrypted memory","medical","financial","*.pdf"):
        if marker not in exclusions: fail(f"missing sensitive-data exclusion: {marker}")
    for path in k["write_paths"]:
        if path.startswith("/") or ".." in Path(path).parts or re.search(r"secret|credential|medical|financial|encrypted",path,re.I):
            fail(f"unsafe write path: {path}")
    for key in ("code_roots","knowledge_roots"):
        for path in c["workspace"][key]:
            if path.startswith("/") or ".." in Path(path).parts: fail(f"workspace root must be relative: {path}")
    if c["workspace"]["store_absolute_paths_in_git"]: fail("absolute paths must not be committed")

def validate_fixture(f):
    if f.get("absolute_paths_persisted") is not False: fail("fixture persists absolute paths")
    if not f.get("repositories"): fail("fixture has no repository examples")
    for r in f["repositories"]:
        p=r["relative_path"]
        if p.startswith("/") or ".." in Path(p).parts: fail(f"unsafe repo path: {p}")
    for root in f["brain_roots"]:
        if root["access"]!="read_only": fail(f"Brain root is not read-only: {root['id']}")
    if not {"credentials","medical","financial","encrypted-memory"}.issubset(set(f["excluded_categories"])):
        fail("fixture omits sensitive categories")

def main():
    config,schema,fixture=load(REGISTRY),load(SCHEMA),load(FIXTURE)
    overlay_schema,overlay_fixture=load(OVERLAY_SCHEMA),load(OVERLAY_FIXTURE)
    if schema.get("$schema")!="https://json-schema.org/draft/2020-12/schema": fail("wrong JSON Schema draft")
    if overlay_schema.get("$schema")!="https://json-schema.org/draft/2020-12/schema": fail("wrong local overlay schema draft")
    try:
        validate_schema_instance(config,schema)
        validate(overlay_fixture,overlay_schema)
    except (ValueError,KeyError,TypeError) as error: fail(str(error))
    semantic_checks(config); validate_fixture(fixture)
    for key in ("code_roots","knowledge_roots"):
        for path in overlay_fixture["workspace"][key]:
            if path.startswith("/") or chr(92) in path or ".." in Path(path).parts:
                fail(f"unsafe local overlay path: {path}")
    unsafe=copy.deepcopy(config); unsafe["knowledge"]["default_access"]="read_write"
    try: validate_schema_instance(unsafe,schema)
    except ValueError: pass
    else: fail("negative regression: writable Brain default accepted")
    unsafe=copy.deepcopy(config); unsafe["orchestration"]["auto_merge"]=True
    try: validate_schema_instance(unsafe,schema)
    except ValueError: pass
    else: fail("negative regression: automatic merge accepted")
    print("Validated Phase 12 policy, Sol/Luna routing, provider adapters, privacy boundaries, Git isolation, and inventory fixture.")

if __name__=="__main__": main()
