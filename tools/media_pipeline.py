#!/usr/bin/env python3
"""X5 media pipeline adapter: tool discovery, pipeline DAG checks, dry-run orchestration, output manifests.

Offline contract only. Nothing here executes a tool, spawns a process, opens a network connection or downloads a
binary. Discovery reads (hashes) the files a manifest declares; the planner emits the exact argv as data; step outputs
are deterministic synthetic bytes. No OpenMontage or HyperFrames run is claimed. Rendering is never marked
published or delivered by this module: that stays a human decision outside the pipeline.
Reuses canonical/sha256_bytes/LIVE_EVIDENCE_MARKER from tools/media_adapters.py.
"""
from __future__ import annotations

import hashlib
import importlib.util
import re
import unicodedata
from pathlib import Path

_spec = importlib.util.spec_from_file_location("media_adapters", Path(__file__).with_name("media_adapters.py"))
_ma = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ma)
canonical, sha256_bytes, LIVE_EVIDENCE_MARKER = _ma.canonical, _ma.sha256_bytes, _ma.LIVE_EVIDENCE_MARKER

SCHEMA_VERSION = "1.0.0"
NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")
CAP_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
ID_RE = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
STATUSES = ("present", "missing", "hash_mismatch", "unsafe_ref", "unreadable")
FLAG_RE = re.compile(r"^--[a-z][a-z0-9-]*(=(.*))?$", re.DOTALL)
ARG_BAD_CHARS = re.compile(r"[;|&$`<>\\\s'\"*?]")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
REF_RE = re.compile(r"^[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*$")
OUT_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
TOKEN_RE = re.compile(r"\{([^{}]*)\}")
DELIVERY_RE = re.compile(r"publi[sc]|deliver|release|approv", re.IGNORECASE)
EXEC_LIKE = {"command", "cmd", "exec", "execute", "run", "script", "shell", "entrypoint", "args", "argv", "env",
             "url", "download", "install", "post_install", "pre_install", "hook", "hooks"}
MAX_READ = 64 * 1024 * 1024


class PipelineError(ValueError):
    pass


def _exact_keys(obj, required: set, optional: set, label: str) -> None:
    if not isinstance(obj, dict):
        raise PipelineError(f"{label} must be an object")
    missing = required - set(obj)
    if missing:
        raise PipelineError(f"{label} missing {sorted(missing)}")
    extra = set(obj) - required - optional
    if extra:
        execs = sorted(str(k) for k in extra if str(k).lower() in EXEC_LIKE)
        if execs:
            raise PipelineError(f"{label} has executable-style field(s) {execs}; the manifest declares data only")
        deliv = sorted(str(k) for k in extra if DELIVERY_RE.search(str(k)))
        if deliv:
            raise PipelineError(f"{label} has delivery-style field(s) {deliv}; the pipeline cannot publish or deliver")
        raise PipelineError(f"{label} has unknown field(s) {sorted(map(str, extra))}")


def _str(v, label: str, rx: re.Pattern | None = None) -> str:
    if not isinstance(v, str) or not v:
        raise PipelineError(f"{label} must be a non-empty string")
    if rx is not None and not rx.fullmatch(v):
        raise PipelineError(f"{label} {v!r} is malformed")
    return v


def skeleton(name: str) -> str:
    """Lookalike key: NFKC + casefold, separators removed."""
    return re.sub(r"[-_\s]", "", unicodedata.normalize("NFKC", name).casefold())


# ---------------------------------------------------------------- (a) manifest and discovery

def validate_manifest(m: dict) -> None:
    _exact_keys(m, {"schema_version", "kind", "tools"}, set(), "manifest")
    if m["schema_version"] != SCHEMA_VERSION or m["kind"] != "tool-manifest":
        raise PipelineError("manifest schema_version/kind mismatch")
    if not isinstance(m["tools"], list) or not m["tools"]:
        raise PipelineError("manifest tools must be a non-empty list")
    names, skels, refs = set(), {}, set()
    for i, t in enumerate(m["tools"]):
        label = f"tool[{i}]"
        _exact_keys(t, {"name", "version", "binary_ref", "binary_sha256", "capabilities"}, set(), label)
        name = _str(t["name"], f"{label}.name", NAME_RE)
        _str(t["version"], f"{label}.version", VERSION_RE)
        ref = _str(t["binary_ref"], f"{label}.binary_ref", REF_RE)
        if any(p in ("", ".", "..") for p in ref.split("/")):
            raise PipelineError(f"{label}.binary_ref must not contain . or .. components")
        _str(t["binary_sha256"], f"{label}.binary_sha256", SHA_RE)
        caps = t["capabilities"]
        if not isinstance(caps, list) or not caps or len(set(map(str, caps))) != len(caps):
            raise PipelineError(f"{label}.capabilities must be a non-empty list without duplicates")
        for c in caps:
            _str(c, f"{label}.capabilities[]", CAP_RE)
        if ref in refs:
            raise PipelineError(f"duplicate binary_ref {ref!r}; each tool needs its own binary")
        refs.add(ref)
        if name in names:
            raise PipelineError(f"duplicate tool name {name!r}")
        sk = skeleton(name)
        if sk in skels:
            raise PipelineError(f"tool names {skels[sk]!r} and {name!r} are lookalikes")
        names.add(name)
        skels[sk] = name


def _hash_file(path: Path) -> str | None:
    h = hashlib.sha256()
    n = 0
    try:
        with path.open("rb") as f:  # read-only; the file is never executed
            while chunk := f.read(1 << 20):
                n += len(chunk)
                if n > MAX_READ:
                    return None
                h.update(chunk)
    except OSError:
        return None
    return h.hexdigest()


def discover_tools(manifest: dict, root: Path) -> dict:
    """Report which declared tools exist under `root` and whether their bytes match the declared sha256.

    Only declared binary_ref paths are read. Nothing is executed, nothing is searched on PATH, nothing is downloaded.
    """
    validate_manifest(manifest)
    if not isinstance(root, (str, Path)) or "\x00" in str(root) or not str(root):
        raise PipelineError("root must be a non-empty path without NUL")
    root = Path(root)
    try:
        root_real = root.resolve()
    except (OSError, RuntimeError) as e:
        raise PipelineError(f"root cannot be resolved: {e}") from e
    entries = []
    for t in manifest["tools"]:
        p = root / t["binary_ref"]
        observed, status = None, "missing"
        parts = Path(t["binary_ref"]).parts
        if any(root.joinpath(*parts[: i + 1]).is_symlink() for i in range(len(parts))):
            status = "unsafe_ref"
        elif p.is_file():
            try:
                p.resolve().relative_to(root_real)
            except ValueError:
                status = "unsafe_ref"
            else:
                observed = _hash_file(p)
                status = ("unreadable" if observed is None else
                          "present" if observed == t["binary_sha256"] else "hash_mismatch")
        entries.append({"name": t["name"], "version": t["version"], "binary_ref": t["binary_ref"],
                        "expected_sha256": t["binary_sha256"], "observed_sha256": observed, "status": status,
                        "capabilities": list(t["capabilities"])})
    return {"schema_version": SCHEMA_VERSION, "kind": "discovery-report",
            "manifest_sha256": sha256_bytes(canonical(manifest)), "tools": entries,
            "present": sorted(e["name"] for e in entries if e["status"] == "present"),
            "missing": sorted(e["name"] for e in entries if e["status"] != "present"),
            "executed": False, "downloaded": False, "live_evidence": LIVE_EVIDENCE_MARKER}


def _verify_report(manifest: dict, report: dict) -> dict:
    """Return name -> report entry, after checking the report is bound to this exact manifest."""
    _exact_keys(report, {"schema_version", "kind", "manifest_sha256", "tools", "present", "missing", "executed",
                         "downloaded", "live_evidence"}, set(), "discovery report")
    if report["kind"] != "discovery-report" or report["executed"] is not False or report["downloaded"] is not False:
        raise PipelineError("discovery report must record executed=false and downloaded=false")
    if report["manifest_sha256"] != sha256_bytes(canonical(manifest)):
        raise PipelineError("discovery report is not for this manifest")
    if not isinstance(report["tools"], list):
        raise PipelineError("discovery report tools must be a list")
    by_name = {}
    for e in report["tools"]:
        _exact_keys(e, {"name", "version", "binary_ref", "expected_sha256", "observed_sha256", "status", "capabilities"},
                    set(), "discovery entry")
        if not isinstance(e["name"], str) or e["name"] in by_name:
            raise PipelineError("discovery entry name must be a unique string")
        if not isinstance(e["status"], str) or e["status"] not in STATUSES:
            raise PipelineError(f"discovery entry {e['name']!r} status is not an allowed value")
        obs = e["observed_sha256"]
        if obs is not None and not (isinstance(obs, str) and SHA_RE.fullmatch(obs)):
            raise PipelineError(f"discovery entry {e['name']!r} observed_sha256 is malformed")
        if e["status"] == "hash_mismatch" and (obs is None or obs == e["expected_sha256"]):
            raise PipelineError(f"discovery entry {e['name']!r} hash_mismatch needs a different observed hash")
        if e["status"] in ("missing", "unsafe_ref", "unreadable") and obs is not None:
            raise PipelineError(f"discovery entry {e['name']!r} is {e['status']} but has an observed hash")
        by_name[e["name"]] = e
    for t in manifest["tools"]:
        e = by_name.get(t["name"])
        if (e is None or e["version"] != t["version"] or e["expected_sha256"] != t["binary_sha256"]
                or e["binary_ref"] != t["binary_ref"] or e["capabilities"] != t["capabilities"]):
            raise PipelineError(f"discovery entry for {t['name']!r} disagrees with the manifest")
        if e["status"] == "present" and e["observed_sha256"] != t["binary_sha256"]:
            raise PipelineError(f"discovery entry for {t['name']!r} claims present with a different hash")
    if len(by_name) != len(manifest["tools"]):
        raise PipelineError("discovery report lists tools the manifest does not declare")
    if report["present"] != sorted(n for n, e in by_name.items() if e["status"] == "present"):
        raise PipelineError("discovery report present list disagrees with tool statuses")
    if report["missing"] != sorted(n for n, e in by_name.items() if e["status"] != "present"):
        raise PipelineError("discovery report missing list disagrees with tool statuses")
    if report["live_evidence"] != LIVE_EVIDENCE_MARKER:
        raise PipelineError("discovery report live_evidence must carry the live-evidence marker")
    return by_name


# ---------------------------------------------------------------- (b) pipeline DAG

def _check_literal_arg(sid: str, a: str) -> None:
    """Constrain the literal text of an argument (tokens already replaced by 'T'). Arguments are data, never run
    here, but a later executor must not receive absolute paths, parent traversal, URLs, shell metacharacters or
    short/odd flags from a pipeline definition. A long flag `--name` or `--name=value` is allowed; the value is
    checked like any other literal."""
    if not a:
        raise PipelineError(f"step {sid!r} has an empty argument")
    if any(not 0x20 <= ord(c) < 0x7F for c in a):
        raise PipelineError(f"step {sid!r} argument has a control or non-ASCII character")
    if ARG_BAD_CHARS.search(a):
        raise PipelineError(f"step {sid!r} argument {a!r} has a shell metacharacter, quote or whitespace")
    value = a
    if a.startswith("-"):
        if not FLAG_RE.fullmatch(a):
            raise PipelineError(f"step {sid!r} argument {a!r} is not a plain long flag (--name or --name=value)")
        value = a.partition("=")[2]
    if "://" in value:
        raise PipelineError(f"step {sid!r} argument {a!r} contains a URL")
    if value.startswith(("/", "~")):
        raise PipelineError(f"step {sid!r} argument {a!r} is an absolute or home path")
    if ".." in value.split("/"):
        raise PipelineError(f"step {sid!r} argument {a!r} has a .. segment")


def validate_pipeline(p: dict, manifest: dict) -> list[str]:
    """Validate shape, declared tools/capabilities, references and acyclicity. Returns step ids in a deterministic
    topological order (ties broken by step_id)."""
    validate_manifest(manifest)
    _exact_keys(p, {"schema_version", "kind", "pipeline_id", "steps"}, set(), "pipeline")
    if p["schema_version"] != SCHEMA_VERSION or p["kind"] != "pipeline":
        raise PipelineError("pipeline schema_version/kind mismatch")
    _str(p["pipeline_id"], "pipeline_id", ID_RE)
    if not isinstance(p["steps"], list) or not p["steps"]:
        raise PipelineError("pipeline steps must be a non-empty list")
    declared = {t["name"]: t for t in manifest["tools"]}
    ids = {}
    for i, s in enumerate(p["steps"]):
        label = f"step[{i}]"
        _exact_keys(s, {"step_id", "tool", "tool_version", "capability", "depends_on", "args", "output_name"},
                    {"tool_sha256"}, label)
        sid = _str(s["step_id"], f"{label}.step_id", ID_RE)
        if sid in ids:
            raise PipelineError(f"duplicate step_id {sid!r}")
        ids[sid] = s
        tool = _str(s["tool"], f"{label}.tool")
        if tool not in declared:
            hint = [n for n in declared if skeleton(n) == skeleton(tool)]
            raise PipelineError(f"{label}.tool {tool!r} is not declared in the manifest"
                                + (f" (lookalike of {hint[0]!r}; names are exact)" if hint else ""))
        _str(s["tool_version"], f"{label}.tool_version", VERSION_RE)
        if "tool_sha256" in s:
            _str(s["tool_sha256"], f"{label}.tool_sha256", SHA_RE)
        if _str(s["capability"], f"{label}.capability", CAP_RE) not in declared[tool]["capabilities"]:
            raise PipelineError(f"{label}: tool {tool!r} does not declare capability {s['capability']!r}")
        _str(s["output_name"], f"{label}.output_name", OUT_RE)
        if not isinstance(s["depends_on"], list) or not all(isinstance(d, str) for d in s["depends_on"]) \
                or len(set(s["depends_on"])) != len(s["depends_on"]):
            raise PipelineError(f"{label}.depends_on must be a list of unique step ids")
        if not isinstance(s["args"], list):
            raise PipelineError(f"{label}.args must be a list")
        for a in s["args"]:
            if not isinstance(a, str) or "\x00" in a or "\n" in a or "\r" in a:
                raise PipelineError(f"{label}.args must be single-line strings")
    for sid, s in ids.items():
        for d in s["depends_on"]:
            if d not in ids:
                raise PipelineError(f"step {sid!r} depends on unknown step {d!r}")
            if d == sid:
                raise PipelineError(f"step {sid!r} depends on itself")
        for a in s["args"]:
            for tok in TOKEN_RE.findall(a):
                if tok == "output" or (tok.startswith("input:") and tok[6:] in s["depends_on"]):
                    continue
                raise PipelineError(f"step {sid!r} arg token {{{tok}}} is not {{output}} or {{input:<dependency>}}")
            rest = TOKEN_RE.sub("", a)
            if "{" in rest or "}" in rest:
                raise PipelineError(f"step {sid!r} has unbalanced braces in an argument")
            _check_literal_arg(sid, TOKEN_RE.sub("T", a))
    indeg = {sid: len(s["depends_on"]) for sid, s in ids.items()}
    ready, order = sorted(k for k, v in indeg.items() if v == 0), []
    while ready:
        n = ready.pop(0)
        order.append(n)
        for sid, s in ids.items():
            if n in s["depends_on"]:
                indeg[sid] -= 1
                if indeg[sid] == 0:
                    ready.append(sid)
        ready.sort()
    if len(order) != len(ids):
        raise PipelineError("pipeline contains a cycle: " + ", ".join(sorted(set(ids) - set(order))))
    return order


# ---------------------------------------------------------------- (c) dry-run plan

def _path(pipeline_id: str, step: dict) -> str:
    return f"work/{pipeline_id}/{step['step_id']}/{step['output_name']}"


def plan_pipeline(pipeline: dict, manifest: dict, report: dict) -> dict:
    """Dry-run plan: exact argv per step as data. Runs nothing. Refuses a step whose tool is not present in the
    discovery report, or whose pinned version/hash differs from the manifest."""
    order = validate_pipeline(pipeline, manifest)
    entries = _verify_report(manifest, report)
    declared = {t["name"]: t for t in manifest["tools"]}
    steps = {s["step_id"]: s for s in pipeline["steps"]}
    out = []
    for n, sid in enumerate(order):
        s = steps[sid]
        t, e = declared[s["tool"]], entries[s["tool"]]
        if e["status"] != "present":
            raise PipelineError(f"step {sid!r}: tool {t['name']!r} is {e['status']}, not in the discovered set")
        if s["tool_version"] != t["version"]:
            raise PipelineError(f"step {sid!r}: version {s['tool_version']} does not match manifest {t['version']}")
        if "tool_sha256" in s and s["tool_sha256"] != t["binary_sha256"]:
            raise PipelineError(f"step {sid!r}: tool_sha256 does not match manifest")

        def sub(a, s=s):
            return TOKEN_RE.sub(lambda m: _path(pipeline["pipeline_id"], s) if m.group(1) == "output"
                                else _path(pipeline["pipeline_id"], steps[m.group(1)[6:]]), a)

        out.append({"step_id": sid, "order": n, "tool": t["name"], "tool_version": t["version"],
                    "tool_sha256": t["binary_sha256"], "capability": s["capability"],
                    "depends_on": sorted(s["depends_on"]), "argv": [t["binary_ref"]] + [sub(a) for a in s["args"]],
                    "output_path": _path(pipeline["pipeline_id"], s)})
    body = {"schema_version": SCHEMA_VERSION, "kind": "plan", "mode": "dry-run", "executed": False,
            "pipeline_id": pipeline["pipeline_id"], "manifest_sha256": sha256_bytes(canonical(manifest)),
            "pipeline_sha256": sha256_bytes(canonical(pipeline)), "steps": out,
            "live_evidence": LIVE_EVIDENCE_MARKER}
    return {**body, "plan_sha256": sha256_bytes(canonical(body))}


def orchestrate(pipeline: dict, manifest: dict, report: dict, execute: bool = False) -> dict:
    if execute is not False:
        raise PipelineError("execution is not part of the offline contract; this orchestrator only plans")
    return plan_pipeline(pipeline, manifest, report)


def verify_plan(plan: dict, pipeline: dict, manifest: dict, report: dict) -> list[str]:
    """Re-derive the plan from pipeline, manifest and discovery report and compare; also check the self-hash.
    Returns problems; never raises."""
    try:
        derived = plan_pipeline(pipeline, manifest, report)
    except PipelineError as e:
        return [f"plan inputs are invalid: {e}"]
    except Exception as e:  # defensive
        return [f"plan inputs are malformed ({type(e).__name__})"]
    if not isinstance(plan, dict):
        return ["plan must be an object"]
    try:
        _exact_keys(plan, {"schema_version", "kind", "mode", "executed", "pipeline_id", "manifest_sha256",
                           "pipeline_sha256", "steps", "live_evidence", "plan_sha256"}, set(), "plan")
    except PipelineError as e:
        return [str(e)]
    problems = []
    if plan["mode"] != "dry-run" or plan["executed"] is not False:
        problems.append("plan must be dry-run with executed=false")
    body = {k: v for k, v in plan.items() if k != "plan_sha256"}
    if sha256_bytes(canonical(body)) != plan["plan_sha256"]:
        problems.append("plan_sha256 does not match plan content")
    if plan != derived:
        problems.append("plan does not match the plan re-derived from the pipeline, manifest and discovery report")
    return problems


# ---------------------------------------------------------------- (d) step outputs and provenance

def _entry_hash(entry: dict) -> str:
    return sha256_bytes(canonical({k: v for k, v in entry.items() if k != "entry_sha256"}))


def synthetic_outputs(plan: dict, pipeline: dict, manifest: dict, report: dict) -> dict:
    """Deterministic fake step outputs: step_id -> (bytes, manifest). Synthetic bytes, no media claim."""
    problems = verify_plan(plan, pipeline, manifest, report)
    if problems:
        raise PipelineError("; ".join(problems))
    results, entries = {}, {}
    for s in plan["steps"]:
        in_sha = sorted(results[d][1]["sha256"] for d in s["depends_on"])
        data = hashlib.sha256(canonical({"plan": plan["plan_sha256"], "step": s["step_id"], "argv": s["argv"],
                                         "inputs": in_sha})).digest() * 2
        entry = {"step_id": s["step_id"], "tool": s["tool"], "tool_version": s["tool_version"],
                 "tool_sha256": s["tool_sha256"], "argv_sha256": sha256_bytes(canonical(s["argv"])),
                 "input_sha256": in_sha, "output_sha256": sha256_bytes(data),
                 "parent_entries": sorted(entries[d]["entry_sha256"] for d in s["depends_on"])}
        entry["entry_sha256"] = _entry_hash(entry)
        entries[s["step_id"]] = entry
        anc, seen = [], set()
        for d in s["depends_on"]:
            for e in results[d][1]["provenance"]:
                if e["step_id"] not in seen:
                    seen.add(e["step_id"])
                    anc.append(e)
        pos = {x["step_id"]: x["order"] for x in plan["steps"]}
        anc.sort(key=lambda e: pos[e["step_id"]])
        results[s["step_id"]] = (data, {
            "schema_version": SCHEMA_VERSION, "kind": "step-output", "step_id": s["step_id"],
            "output_path": s["output_path"], "sha256": sha256_bytes(data), "bytes": len(data),
            "plan_sha256": plan["plan_sha256"], "publication": "not_published", "synthetic": True,
            "provenance": anc + [entry]})
    return results


OUTPUT_KEYS = {"schema_version", "kind", "step_id", "output_path", "sha256", "bytes", "plan_sha256", "publication",
               "synthetic", "provenance"}
ENTRY_KEYS = {"step_id", "tool", "tool_version", "tool_sha256", "argv_sha256", "input_sha256", "output_sha256",
              "parent_entries", "entry_sha256"}
ENTRY_STR_KEYS = ("step_id", "tool", "tool_version", "tool_sha256", "argv_sha256", "output_sha256", "entry_sha256")


def _entry_types_ok(e) -> bool:
    return (all(isinstance(e[k], str) for k in ENTRY_STR_KEYS)
            and all(isinstance(e[k], list) and all(isinstance(x, str) for x in e[k])
                    for k in ("input_sha256", "parent_entries")))


def verify_step_outputs(plan: dict, outputs: dict, pipeline: dict, manifest: dict, report: dict) -> list[str]:
    """Return problems (empty means pass). Never raises on malformed plan or outputs."""
    problems = verify_plan(plan, pipeline, manifest, report)
    if problems:
        return problems
    if not isinstance(outputs, dict):
        return ["outputs must be an object keyed by step id"]
    try:
        return _check_outputs(plan, outputs)
    except Exception as e:  # defensive: malformed records must surface as problems, never as exceptions
        return [f"malformed outputs ({type(e).__name__})"]


def _check_outputs(plan: dict, outputs: dict) -> list[str]:
    steps = {s["step_id"]: s for s in plan["steps"]}
    problems = []
    if set(outputs) != set(steps):
        problems.append(f"outputs must cover exactly the planned steps; got {sorted(map(str, outputs))}")
    recs = {}
    for sid in steps:
        if sid not in outputs:
            continue
        rec = outputs[sid]
        if not (type(rec) is tuple and len(rec) == 2 and isinstance(rec[0], (bytes, bytearray)) and isinstance(rec[1], dict)):
            problems.append(f"{sid}: output record must be a (bytes, manifest) tuple")
            continue
        try:
            _exact_keys(rec[1], OUTPUT_KEYS, set(), f"{sid} output")
        except PipelineError as e:
            problems.append(str(e))
            continue
        recs[sid] = rec
    shas = {sid: m["sha256"] for sid, (_, m) in recs.items() if isinstance(m["sha256"], str)}
    for s in plan["steps"]:
        sid = s["step_id"]
        if sid not in recs:
            continue
        data, m = recs[sid]
        if m["publication"] != "not_published":
            problems.append(f"{sid}: pipeline outputs cannot be published or delivered (publication={m['publication']!r})")
        if m["schema_version"] != SCHEMA_VERSION:
            problems.append(f"{sid}: output schema_version must be {SCHEMA_VERSION}")
        if m["kind"] != "step-output" or m["synthetic"] is not True or m["step_id"] != sid:
            problems.append(f"{sid}: output kind/synthetic/step_id mismatch")
        if m["plan_sha256"] != plan["plan_sha256"] or m["output_path"] != s["output_path"]:
            problems.append(f"{sid}: output not bound to this plan")
        if sha256_bytes(bytes(data)) != m["sha256"] or len(data) != m["bytes"]:
            problems.append(f"{sid}: output sha256/size does not match bytes")
        prov = m["provenance"]
        if not isinstance(prov, list) or not prov:
            problems.append(f"{sid}: provenance chain missing")
            continue
        by_step, hashes, bad = {}, set(), False
        for e in prov:
            try:
                _exact_keys(e, ENTRY_KEYS, set(), f"{sid} provenance entry")
            except PipelineError as err:
                problems.append(str(err))
                bad = True
                break
            if not _entry_types_ok(e):
                problems.append(f"{sid}: provenance entry has a field of the wrong type")
                bad = True
                break
            if e["step_id"] in by_step or e["entry_sha256"] in hashes:
                problems.append(f"{sid}: duplicate provenance entry for step {e['step_id']!r}")
                bad = True
                break
            by_step[e["step_id"]] = e
            hashes.add(e["entry_sha256"])
        if bad:
            continue
        anc, stack = set(), list(s["depends_on"])
        while stack:
            d = stack.pop()
            if d not in anc:
                anc.add(d)
                stack.extend(steps[d]["depends_on"])
        if set(by_step) != anc | {sid} or len(prov) != len(anc) + 1:
            problems.append(f"{sid}: provenance steps differ from the plan's ancestry")
            continue
        if prov[-1]["step_id"] != sid or prov[-1]["output_sha256"] != m["sha256"]:
            problems.append(f"{sid}: provenance does not end in this step's output")
        for pos, e in enumerate(prov):
            ps = steps[e["step_id"]]
            who = f"{sid}: provenance entry {e['step_id']!r}"
            if _entry_hash(e) != e["entry_sha256"]:
                problems.append(f"{who} hash altered")
            if (e["tool"], e["tool_version"], e["tool_sha256"]) != (ps["tool"], ps["tool_version"], ps["tool_sha256"]):
                problems.append(f"{who} disagrees with the plan")
            if e["argv_sha256"] != sha256_bytes(canonical(ps["argv"])):
                problems.append(f"{who} argv differs from plan")
            if any(d not in by_step or list(by_step).index(d) >= pos for d in ps["depends_on"]):
                problems.append(f"{who} is not after its dependencies in the chain")
            elif e["parent_entries"] != sorted(by_step[d]["entry_sha256"] for d in ps["depends_on"]):
                problems.append(f"{who} parents do not match its dependencies' entries")
            if all(d in shas for d in ps["depends_on"]):
                if e["input_sha256"] != sorted(shas[d] for d in ps["depends_on"]):
                    problems.append(f"{who} input hashes differ from the actual dependency outputs")
            if e["step_id"] in shas and e["output_sha256"] != shas[e["step_id"]]:
                problems.append(f"{who} output hash differs from that step's actual output")
    return problems


