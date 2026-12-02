#!/usr/bin/env python3
"""Static validation for the opt-in Claude supervised profile (stdlib only)."""
import json, re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/"providers/claude/profiles/supervised"
AGENTS={"architect","frontend-engineer","backend-engineer","test-engineer","code-reviewer","security-reviewer","documentation-writer"}
SKILLS={"supervised-feature-development","supervised-bug-investigation","supervised-code-review","supervised-release-readiness"}

def fail(msg):
    print("ERROR: "+msg,file=sys.stderr); raise SystemExit(1)

def load(path):
    try: value=json.loads(path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: fail(f"{path.relative_to(ROOT)}: {exc}")
    if not isinstance(value,dict): fail(f"{path.relative_to(ROOT)} must be an object")
    return value

def settings(path, project=False):
    data=load(path); perms=data.get("permissions",{})
    if perms.get("defaultMode")!="default": fail(f"{path.name}: supervised profile must use default permission mode")
    if perms.get("allow"): fail(f"{path.name}: broad allow rules are forbidden")
    if not any(".env" in x for x in perms.get("deny",[])): fail(f"{path.name}: .env deny missing")
    if not any("git push" in x for x in perms.get("ask",[])): fail(f"{path.name}: git push approval missing")
    if project:
        hooks=data.get("hooks",{})
        if not {"PreToolUse","SessionStart","PostToolUse"}.issubset(hooks): fail("project hook events incomplete")
        raw=json.dumps(hooks)
        if "block-destructive.sh" not in raw or "audit-event.py" not in raw: fail("expected hooks are not referenced")

def main():
    settings(PROFILE/"user.settings.json")
    settings(PROFILE/"project.settings.json",True)
    names=set()
    for path in (PROFILE/"agents").glob("*.md"):
        text=path.read_text(encoding="utf-8")
        m=re.match(r"^---\n(.*?)\n---\n",text,re.S)
        if not m: fail(f"{path.name}: YAML frontmatter missing")
        front=m.group(1)
        n=re.search(r"^name:\s*([a-z0-9-]+)\s*$",front,re.M)
        model=re.search(r"^model:\s*(sonnet|opus|haiku)\s*$",front,re.M)
        if not n or not model: fail(f"{path.name}: invalid agent name/model")
        if n.group(1) in names: fail("duplicate agent name")
        names.add(n.group(1))
        if n.group(1) in {"architect","code-reviewer","security-reviewer"} and "permissionMode: plan" not in front:
            fail(f"{n.group(1)} must be plan-only")
    if names!=AGENTS: fail(f"agent set mismatch: {sorted(names)}")
    registry=load(ROOT/"registry/skills.json")
    for skill in SKILLS:
        path=ROOT/"skills"/skill/"SKILL.md"
        if not path.is_file() or registry.get(skill)!=f"skills/{skill}": fail(f"skill missing or unregistered: {skill}")
        if f"name: {skill}" not in path.read_text(encoding="utf-8"): fail(f"skill frontmatter mismatch: {skill}")
    hook=(PROFILE/"hooks/audit-event.py").read_text(encoding="utf-8")
    if any(token in hook for token in ("tool_input","tool_response")): fail("audit hook must not capture tool content")
    if "session_id" not in hook or "tool_name" not in hook: fail("audit metadata fields missing")
    manifest=load(ROOT/"providers/claude/manifest.json")
    if "supervised-autonomy-profile" not in manifest.get("capabilities",[]): fail("provider manifest capability missing")
    print("Validated Claude supervised profile: 2 settings profiles, 7 agents, 4 skills, metadata-only hook.")
if __name__=="__main__": main()
