#!/usr/bin/env python3
"""W9 technology and skill capability resolution. Pure stdlib; offline; reports only, never installs.

Maps task requirements plus detected project stack evidence to skills, agent profiles, provider/runtime support
and validation profiles, using only registry data:
  - skills and validation profiles from a capability catalog (registry/capability-catalog.example.json), whose
    skill ids must exist in registry/skills.json (B7);
  - agent profiles from the W2 registry (tools/agent_profile_registry.py), validated before use;
  - provider support from a provider compatibility registry (W6 shape).
A capability missing from those registries is `unsupported` with a reason code; nothing is guessed, inferred
from a suggestion list, or installed. The result carries no install/command field and a stable SHA-256.
Ids must already be canonical (lowercase, no whitespace); they are rejected, not normalised, so two spellings
can never select different things. See docs/capability-resolution-and-eval-harness.md.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import agent_intelligence_contracts as aic  # noqa: E402
import agent_profile_registry as apr  # noqa: E402

SCHEMA_VERSION = "1.0.0"
RESOLVER_VERSION = "0.1.0"
DEFAULT_CATALOG = ROOT / "registry" / "capability-catalog.example.json"
DEFAULT_PROFILES = ROOT / "registry" / "agent-profiles.example.json"
DEFAULT_PROVIDERS = ROOT / "registry" / "provider-compatibility.example.json"
DEFAULT_SKILLS = ROOT / "registry" / "skills.json"

SKILL_STATUSES = ("draft", "active", "deprecated")
STACK_EVIDENCE = ("detected", "declared", "candidate", "unknown")
ACCEPTED_EVIDENCE = ("detected", "declared")  # candidate/unknown never count as adopted
PROVIDER_EVIDENCE = ("documented", "observed")
REASONS = (
    "technology_not_in_catalog", "not_in_project_stack", "stack_evidence_not_adopted", "invalid_project_version",
    "task_constraint_unsatisfied", "no_applicable_skill", "no_active_agent_profile", "no_validation_profile",
    "provider_not_in_registry", "provider_version_unknown", "provider_version_out_of_range",
    "provider_range_ambiguous", "provider_capability_unsupported",
)

_ID = re.compile(r"^[a-z][a-z0-9._-]{0,63}\Z")
_VERSION = re.compile(r"^(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){0,2}\Z")
_TOKEN = re.compile(r"^(>=|<=|==|>|<|=)?((0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){0,2})\Z")
_MAX_CONSTRAINT = 64


class ResolutionError(ValueError):
    """Invalid input, catalog or result. An unsupported capability is a result, never an exception."""


def _check_id(value, label: str) -> str:
    if not isinstance(value, str) or not _ID.match(value):
        raise ResolutionError(f"{label} must be a canonical lowercase id (no spaces, no capitals): {value!r}")
    return value


def _keys(obj, allowed: set, required: set, label: str) -> None:
    if not isinstance(obj, dict):
        raise ResolutionError(f"{label} must be an object")
    extra = set(obj) - allowed
    if extra:
        raise ResolutionError(f"{label}: unknown fields {sorted(extra)}")
    missing = required - set(obj)
    if missing:
        raise ResolutionError(f"{label}: missing fields {sorted(missing)}")


def parse_version(text) -> tuple:
    """'10', '10.2' and '10.2.1' are valid (missing parts are 0). Anything else, including prereleases, is not."""
    if not isinstance(text, str) or not _VERSION.match(text):
        raise ResolutionError(f"invalid version {text!r}")
    parts = [int(p) for p in text.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def parse_constraint(text) -> list:
    """Space-separated comparators, all of which must hold: '>=18 <20', '=1.2', '<2.0.0'. A bare version means ==."""
    if not isinstance(text, str) or not text.strip() or len(text) > _MAX_CONSTRAINT:
        raise ResolutionError(f"invalid version constraint {text!r}")
    out = []
    for token in text.split():
        match = _TOKEN.match(token)
        if not match:
            raise ResolutionError(f"invalid constraint token {token!r} in {text!r}")
        op = match.group(1) or "=="
        out.append(("==" if op == "=" else op, parse_version(match.group(2))))
    return out


def satisfies(version: str, constraint: str) -> bool:
    have = parse_version(version)
    for op, want in parse_constraint(constraint):
        ok = {">=": have >= want, "<=": have <= want, ">": have > want, "<": have < want, "==": have == want}[op]
        if not ok:
            return False
    return True


# --- loading and validating registries ---------------------------------------------------------

def load_json(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def check_catalog(catalog: dict, skills_registry: dict | None = None) -> None:
    _keys(catalog, {"schema_version", "catalog_id", "description", "technologies", "skills", "validation_profiles"},
          {"schema_version", "catalog_id", "technologies", "skills", "validation_profiles"}, "catalog")
    if catalog["schema_version"] != SCHEMA_VERSION:
        raise ResolutionError("catalog: unsupported schema_version")
    for key in ("technologies", "skills", "validation_profiles"):
        if not isinstance(catalog[key], list) or not catalog[key]:
            raise ResolutionError(f"catalog.{key} must be a non-empty array")
    techs: set = set()
    for t in catalog["technologies"]:
        _keys(t, {"id", "description"}, {"id"}, "technology")
        if _check_id(t["id"], "technology.id") in techs:
            raise ResolutionError(f"duplicate technology id {t['id']}")
        techs.add(t["id"])
    vps: set = set()
    for v in catalog["validation_profiles"]:
        _keys(v, {"id", "technology", "required_provider_capabilities"}, {"id", "technology"}, "validation_profile")
        if _check_id(v["id"], "validation_profile.id") in vps:
            raise ResolutionError(f"duplicate validation profile id {v['id']}")
        vps.add(v["id"])
        if v["technology"] not in techs:
            raise ResolutionError(f"validation profile {v['id']} references unknown technology {v['technology']}")
        for cap in v.get("required_provider_capabilities", []):
            _check_id(cap, "validation_profile.required_provider_capabilities")
    seen: set = set()
    for s in catalog["skills"]:
        _keys(s, {"skill_id", "version", "status", "technologies", "agent_roles"},
              {"skill_id", "version", "status", "technologies", "agent_roles"}, "skill")
        _check_id(s["skill_id"], "skill.skill_id")
        parse_version(s["version"])
        if (s["skill_id"], s["version"]) in seen:
            raise ResolutionError(f"duplicate skill {s['skill_id']}@{s['version']}")
        seen.add((s["skill_id"], s["version"]))
        if s["status"] not in SKILL_STATUSES:
            raise ResolutionError(f"skill {s['skill_id']}: status must be one of {SKILL_STATUSES}")
        if not isinstance(s["technologies"], dict) or not s["technologies"]:
            raise ResolutionError(f"skill {s['skill_id']}: technologies must be a non-empty object")
        for tech, constraint in s["technologies"].items():
            if tech not in techs:
                raise ResolutionError(f"skill {s['skill_id']} references unknown technology {tech}")
            parse_constraint(constraint)
        roles = s["agent_roles"]
        if not isinstance(roles, list) or not roles or any(r not in apr.ROLES for r in roles):
            raise ResolutionError(f"skill {s['skill_id']}: agent_roles must be a non-empty list of {apr.ROLES}")
        if skills_registry is not None and s["skill_id"] not in skills_registry:
            raise ResolutionError(f"skill {s['skill_id']} is not in the skills registry")
    active: dict = {}
    for s in catalog["skills"]:
        if s["status"] == "active":
            if s["skill_id"] in active:
                raise ResolutionError(f"skill {s['skill_id']}: more than one active version")
            active[s["skill_id"]] = s["version"]


def check_provider_registry(registry: dict) -> None:
    _keys(registry, {"schema_version", "registry_id", "principle", "providers"}, {"schema_version", "providers"},
          "provider registry")
    if not isinstance(registry["providers"], list) or not registry["providers"]:
        raise ResolutionError("provider registry: providers must be a non-empty array")
    for entry in registry["providers"]:
        _keys(entry, {"provider", "version_range", "capabilities"}, {"provider", "version_range", "capabilities"},
              "provider entry")
        _check_id(entry["provider"], "provider.provider")
        parse_constraint(entry["version_range"])
        for cap in entry["capabilities"]:
            _keys(cap, {"capability", "support", "evidence_level", "evidence_ref"},
                  {"capability", "support", "evidence_level", "evidence_ref"}, "provider capability")


def check_request(request: dict) -> None:
    _keys(request, {"task_ref", "requirements", "project_stack", "provider_targets"},
          {"task_ref", "requirements", "project_stack"}, "request")
    if not aic._nonempty_str(request["task_ref"]):
        raise ResolutionError("request.task_ref is required")
    reqs = request["requirements"]
    if not isinstance(reqs, list) or not reqs:
        raise ResolutionError("request.requirements must be a non-empty array")
    seen: set = set()
    for r in reqs:
        _keys(r, {"requirement_id", "technology", "version_constraint", "role", "provider_capabilities"},
              {"requirement_id", "technology"}, "requirement")
        if _check_id(r["requirement_id"], "requirement_id") in seen:
            raise ResolutionError(f"duplicate requirement_id {r['requirement_id']}")
        seen.add(r["requirement_id"])
        _check_id(r["technology"], "requirement.technology")
        if "version_constraint" in r:
            parse_constraint(r["version_constraint"])
        if "role" in r and r["role"] not in apr.ROLES:
            raise ResolutionError(f"requirement {r['requirement_id']}: unknown role {r['role']!r}")
        caps = r.get("provider_capabilities", [])
        if not isinstance(caps, list) or len(set(caps)) != len(caps):
            raise ResolutionError(f"requirement {r['requirement_id']}: provider_capabilities must be a list without duplicates")
        for cap in caps:
            _check_id(cap, "requirement.provider_capabilities")
        if caps and not request.get("provider_targets"):
            raise ResolutionError(f"requirement {r['requirement_id']} asks for provider capabilities but request has no provider_targets")
    techs: set = set()
    stack = request["project_stack"]
    if not isinstance(stack, list):
        raise ResolutionError("request.project_stack must be an array")
    for item in stack:
        _keys(item, {"technology", "version", "evidence", "evidence_ref"}, {"technology", "evidence"}, "project_stack item")
        if _check_id(item["technology"], "project_stack.technology") in techs:
            raise ResolutionError(f"duplicate project_stack technology {item['technology']}")
        techs.add(item["technology"])
        if item["evidence"] not in STACK_EVIDENCE:
            raise ResolutionError(f"project_stack {item['technology']}: evidence must be one of {STACK_EVIDENCE}")
    targets = request.get("provider_targets", [])
    if not isinstance(targets, list):
        raise ResolutionError("request.provider_targets must be an array")
    seen_t: set = set()
    for t in targets:
        _keys(t, {"provider", "version"}, {"provider"}, "provider_target")
        if _check_id(t["provider"], "provider_target.provider") in seen_t:
            raise ResolutionError(f"duplicate provider target {t['provider']}")
        seen_t.add(t["provider"])


# --- resolution --------------------------------------------------------------------------------

def _reason(code: str, detail: str) -> dict:
    return {"code": code, "detail": detail}


def _provider_support(registry: dict, target: dict, caps: list):
    provider, version = target["provider"], target.get("version")
    entries = [e for e in registry["providers"] if e["provider"] == provider]
    detail = {"provider": provider, "version": version, "capabilities": {}}
    if not entries:
        return detail, [_reason("provider_not_in_registry", provider)]
    if version is None:
        return detail, [_reason("provider_version_unknown", f"{provider}: no version given, support cannot be matched to a range")]
    try:
        parse_version(version)
    except ResolutionError:
        return detail, [_reason("provider_version_unknown", f"{provider}: version {version!r} is not a plain version")]
    matching = [e for e in entries if satisfies(version, e["version_range"])]
    if not matching:
        return detail, [_reason("provider_version_out_of_range", f"{provider}@{version}")]
    if len(matching) > 1:
        return detail, [_reason("provider_range_ambiguous", f"{provider}@{version} matches {len(matching)} ranges")]
    by_cap = {c["capability"]: c for c in matching[0]["capabilities"]}
    reasons = []
    for cap in caps:
        c = by_cap.get(cap)
        ok = bool(c) and c["support"] == "supported" and c["evidence_level"] in PROVIDER_EVIDENCE \
            and aic._nonempty_str(c["evidence_ref"])
        detail["capabilities"][cap] = "supported" if ok else "unsupported"
        if not ok:
            why = "not recorded" if not c else f"support={c['support']}, evidence={c['evidence_level']}"
            reasons.append(_reason("provider_capability_unsupported", f"{provider}@{version} {cap}: {why}"))
    return detail, reasons


def _resolve_one(req: dict, request: dict, catalog: dict, profiles: dict, providers: dict) -> dict:
    tech = req["technology"]
    reasons: list = []
    out = {"requirement_id": req["requirement_id"], "technology": tech, "status": "unsupported", "reasons": reasons,
           "project_version": None, "selected_skills": [], "rejected_skills": [], "agent_profiles": [],
           "validation_profiles": [], "provider_support": []}
    if tech not in {t["id"] for t in catalog["technologies"]}:
        reasons.append(_reason("technology_not_in_catalog", tech))
        return out
    item = {i["technology"]: i for i in request["project_stack"]}.get(tech)
    if item is None:
        reasons.append(_reason("not_in_project_stack", tech))
        return out
    if item["evidence"] not in ACCEPTED_EVIDENCE:
        reasons.append(_reason("stack_evidence_not_adopted", f"{tech}: evidence is {item['evidence']}"))
        return out
    version = item.get("version")
    try:
        parse_version(version)
    except ResolutionError:
        reasons.append(_reason("invalid_project_version", f"{tech}: {version!r}"))
        return out
    out["project_version"] = version
    if "version_constraint" in req and not satisfies(version, req["version_constraint"]):
        reasons.append(_reason("task_constraint_unsatisfied", f"{tech} {version} does not satisfy {req['version_constraint']}"))
        return out

    roles: set = set()
    for s in sorted(catalog["skills"], key=lambda s: (s["skill_id"], parse_version(s["version"]))):
        constraint = s["technologies"].get(tech)
        if constraint is None:
            continue
        ref = f"{s['skill_id']}@{s['version']}"
        if s["status"] != "active":
            out["rejected_skills"].append({"skill": ref, "reason": "skill_not_active", "detail": f"status {s['status']}"})
        elif not satisfies(version, constraint):
            out["rejected_skills"].append({"skill": ref, "reason": "skill_constraint_unsatisfied",
                                           "detail": f"{tech} {version} does not satisfy {constraint}"})
        else:
            out["selected_skills"].append(ref)
            roles.update(s["agent_roles"])
    if not out["selected_skills"]:
        reasons.append(_reason("no_applicable_skill", f"{tech} {version}"))
    elif "role" in req:
        if req["role"] in roles:
            roles = {req["role"]}
        else:
            roles = set()
            reasons.append(_reason("no_active_agent_profile", f"role {req['role']} is not served by the selected skills"))
    for role in sorted(roles):
        found = sorted(f"{e['agent_id']}@{e['version']}" for e in profiles["profiles"]
                       if e["status"] == "active" and e["role"] == role)
        if found:
            out["agent_profiles"].append({"role": role, "candidates": found, "selected": found[0]})
        else:
            reasons.append(_reason("no_active_agent_profile", f"role {role}"))
    vps = sorted((v for v in catalog["validation_profiles"] if v["technology"] == tech), key=lambda v: v["id"])
    out["validation_profiles"] = [v["id"] for v in vps]
    if not vps:
        reasons.append(_reason("no_validation_profile", tech))
    caps = sorted(set(req.get("provider_capabilities", [])) | {c for v in vps for c in v.get("required_provider_capabilities", [])})
    if caps:
        for target in sorted(request.get("provider_targets", []), key=lambda t: t["provider"]):
            detail, why = _provider_support(providers, target, caps)
            out["provider_support"].append(detail)
            reasons.extend(why)
    reasons.sort(key=lambda r: (r["code"], r["detail"]))
    out["status"] = "unsupported" if reasons else "resolved"
    return out


def result_digest(result: dict) -> str:
    body = {k: v for k, v in result.items() if k != "result_sha256"}
    return aic.sha256_text(aic.canonical(body))


def resolve(request: dict, *, catalog: dict | None = None, profiles: dict | None = None,
            providers: dict | None = None, skills_registry: dict | None = None) -> dict:
    """Resolve every requirement. Deterministic: same inputs, same result and same result_sha256."""
    catalog = catalog if catalog is not None else load_json(DEFAULT_CATALOG)
    profiles = profiles if profiles is not None else load_json(DEFAULT_PROFILES)
    providers = providers if providers is not None else load_json(DEFAULT_PROVIDERS)
    skills_registry = skills_registry if skills_registry is not None else load_json(DEFAULT_SKILLS)
    check_catalog(catalog, skills_registry)
    check_provider_registry(providers)
    problems = apr.check_profile_registry(profiles)
    if problems:
        raise ResolutionError("agent profile registry is invalid: " + "; ".join(problems))
    check_request(request)
    results = sorted((_resolve_one(r, request, catalog, profiles, providers) for r in request["requirements"]),
                     key=lambda r: r["requirement_id"])
    result = {
        "schema_version": SCHEMA_VERSION,
        "resolver_version": RESOLVER_VERSION,
        "task_ref": request["task_ref"],
        "mutations": "none",
        "inputs": {name: aic.sha256_text(aic.canonical(doc)) for name, doc in
                   (("request", request), ("catalog", catalog), ("agent_profiles", profiles),
                    ("provider_compatibility", providers))},
        "results": results,
        "summary": {"requirements": len(results),
                    "resolved": sum(r["status"] == "resolved" for r in results),
                    "unsupported": sum(r["status"] == "unsupported" for r in results)},
    }
    result["result_sha256"] = result_digest(result)
    return result


_RESULT_KEYS = {"schema_version", "resolver_version", "task_ref", "mutations", "inputs", "results", "summary", "result_sha256"}
_FORBIDDEN_KEYS = {"install", "command", "commands", "install_command", "run"}


def _walk_keys(node):
    if isinstance(node, dict):
        for k, v in node.items():
            yield k
            yield from _walk_keys(v)
    elif isinstance(node, list):
        for v in node:
            yield from _walk_keys(v)


def verify_result(result: dict) -> None:
    """Refuse a result whose hash, summary or statuses were edited, or that carries an install/command field."""
    _keys(result, _RESULT_KEYS, _RESULT_KEYS, "result")
    if result["mutations"] != "none":
        raise ResolutionError("result must declare mutations: none")
    if _FORBIDDEN_KEYS & set(_walk_keys(result)):
        raise ResolutionError("result must not carry install or command fields")
    if result["result_sha256"] != result_digest(result):
        raise ResolutionError("result_sha256 does not match the content")
    rows = result["results"]
    ids = [r.get("requirement_id") for r in rows]
    if len(set(ids)) != len(ids):
        raise ResolutionError("duplicate requirement_id in results")
    for r in rows:
        reasons = r.get("reasons")
        if r.get("status") not in ("resolved", "unsupported") or not isinstance(reasons, list):
            raise ResolutionError(f"{r.get('requirement_id')}: malformed status or reasons")
        if (r["status"] == "resolved") != (not reasons):
            raise ResolutionError(f"{r['requirement_id']}: status disagrees with reasons")
        for reason in reasons:
            if reason.get("code") not in REASONS:
                raise ResolutionError(f"{r['requirement_id']}: unknown reason code {reason.get('code')!r}")
    expected = {"requirements": len(rows), "resolved": sum(r["status"] == "resolved" for r in rows),
                "unsupported": sum(r["status"] == "unsupported" for r in rows)}
    if result["summary"] != expected:
        raise ResolutionError("summary disagrees with the recorded results")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: capability_resolver.py REQUEST.json")
    print(json.dumps(resolve(load_json(sys.argv[1])), indent=2, sort_keys=True))
