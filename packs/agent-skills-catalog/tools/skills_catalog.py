#!/usr/bin/env python3
"""Print install plans from catalog.json. Never executes an install command."""
import argparse, json, sys
from pathlib import Path

CATALOG = Path(__file__).resolve().parent.parent / "catalog.json"
INSTALL = {"install"}
RISKY = {"conflicts", "not-recommended"}


def load(path=CATALOG):
    return json.loads(Path(path).read_text())


def commands(item, agent, cat):
    target = cat["agentTargets"][agent]
    if item["kind"] == "skill":
        s = item["skill"]
        return [f"npx skills add {s['source']} --skill {s['name']} -a {target['skillsCliAgent']} -y"]
    if item["kind"] == "plugin" and target["supportsPlugins"]:
        p = item["plugin"]
        return [f"/plugin marketplace add {p['marketplace']}",
                f"/plugin install {p['plugin']}@{p['marketplaceName']}"]
    if item["kind"] == "mod" and target["supportsPlugins"]:
        return [f"npx claude-code-templates@latest --mod {item['mod']['path']}  # unpinned: pin a version or read the source first"]
    if item["kind"] == "marketplace" and target["supportsPlugins"]:
        return [f"/plugin marketplace add {item['marketplace']['source']}  # then install single plugins by name"]
    if item["kind"] == "cli":
        return [item["terminal"]]
    return []


def plan(cat, agent, include=()):
    out = []
    for item in cat["items"]:
        wanted = item["decision"] in INSTALL or item["id"] in include
        if not wanted or agent not in item["agents"]:
            continue
        out.append({"id": item["id"], "decision": item["decision"], "hooks": bool(item.get("hooks")),
                    "reason": item["reason"], "commands": commands(item, agent, cat)})
    return out


def validate(cat):
    errors = []
    ids = [i["id"] for i in cat["items"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate item id")
    for i in cat["items"]:
        if i["kind"] == "plugin" and "plugin" not in i:
            errors.append(i["id"] + ": plugin entry missing plugin block")
        if i["kind"] == "mod" and "mod" not in i:
            errors.append(i["id"] + ": mod entry missing mod block")
        if i["kind"] == "mod" and i["decision"] in INSTALL:
            errors.append(i["id"] + ": unpinned mods cannot be install by default")
        if i["kind"] == "marketplace" and ("marketplace" not in i or i["decision"] in INSTALL):
            errors.append(i["id"] + ": marketplace entry invalid or install by default")
        if i["kind"] == "skill" and "skill" not in i:
            errors.append(i["id"] + ": skill entry missing skill block")
        if i["decision"] == "install" and (i.get("hooks") or i.get("thirdParty")):
            errors.append(i["id"] + ": install decision on hooked or third-party item")
        if i.get("hooks") and i["decision"] in INSTALL:
            errors.append(i["id"] + ": hooks cannot be install by default")
        if not set(i["agents"]) <= set(cat["agentTargets"]):
            errors.append(i["id"] + ": unknown agent")
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["plan", "validate", "list"])
    ap.add_argument("--agent", choices=["claude", "codex", "cursor", "gemini", "grok"], default="claude")
    ap.add_argument("--include", action="append", default=[], help="item id to add beyond the default install set")
    ap.add_argument("--catalog", default=str(CATALOG))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    cat = load(a.catalog)
    if a.action == "validate":
        errs = validate(cat)
        for e in errs:
            print("ERROR: " + e, file=sys.stderr)
        print("catalog ok" if not errs else f"{len(errs)} error(s)")
        return 1 if errs else 0
    if a.action == "list":
        for i in cat["items"]:
            print(f"{i['id']:20} {i['decision']:18} {i['reason']}")
        return 0
    unknown = [x for x in a.include if x not in {i['id'] for i in cat['items']}]
    if unknown:
        print("ERROR: unknown item " + ", ".join(unknown), file=sys.stderr)
        return 1
    steps = plan(cat, a.agent, a.include)
    if a.json:
        print(json.dumps(steps, indent=2))
        return 0
    print(f"# Plan for {a.agent}. Review, then run each command yourself. Nothing is executed.")
    for s in steps:
        flag = " [HAS HOOKS]" if s["hooks"] else ""
        print(f"\n## {s['id']} ({s['decision']}){flag}: {s['reason']}")
        for c in s["commands"] or ["(no install path for this agent)"]:
            print(c)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
