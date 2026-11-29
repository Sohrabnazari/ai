#!/usr/bin/env python3
"""Validate pack manifests, dependency graph, and install mappings."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ID=re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER=re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?$")
PROVIDERS={"claude","codex","cursor","gemini","grok"}
def fail(msg):
 print("ERROR: "+msg,file=sys.stderr); raise SystemExit(1)
def read(p):
 try:return json.loads(p.read_text())
 except Exception as e:fail(f"{p}: {e}")
def safe(p):
 q=Path(p);return bool(p) and "\\" not in p and ":" not in p and not q.is_absolute() and all(x not in ("",".","..") for x in p.split("/"))
def main():
 schema=read(ROOT/"schemas/pack.schema.json")
 if schema.get("$schema")!="https://json-schema.org/draft/2020-12/schema":fail("wrong schema draft")
 projection_schema=schema.get("properties",{}).get("projections",{}).get("items",{}).get("properties",{})
 if projection_schema.get("destination",{}).get("pattern")!=r"^\.claude/":fail("invalid provider projection destination schema")
 reg=read(ROOT/"registry/packs.json"); providers=set(read(ROOT/"registry/providers.json")); skills=read(ROOT/"registry/skills.json")
 if providers!=PROVIDERS:fail("provider registry mismatch")
 manifests={}
 for pid,rel in reg.items():
  if not ID.fullmatch(pid):fail("invalid pack ID "+pid)
  folder=ROOT/rel
  if folder.parent!=ROOT/"packs" or not folder.is_dir():fail(pid+": invalid registry path")
  d=read(folder/"manifest.json")
  required={"id","name","version","description","dependencies","providers","install","files"}
  if set(d)-required-{"readsFromFrontend","projections"} or not required<=set(d):fail(pid+": missing or unexpected manifest fields")
  if d["id"]!=pid or not SEMVER.fullmatch(d["version"]):fail(pid+": invalid id/version")
  dep=d["dependencies"]
  if not isinstance(dep,dict) or set(dep)-{"core","packs","skills"} or not SEMVER.fullmatch(dep.get("core","")):fail(pid+": invalid dependencies")
  if any(x not in reg for x in dep.get("packs",[])):fail(pid+": unknown pack dependency")
  for s in dep.get("skills",[]):
   if s not in skills or not (ROOT/skills[s]/"SKILL.md").is_file():fail(pid+": unknown skill "+s)
  if not isinstance(d["providers"],list) or not d["providers"] or not set(d["providers"])<=providers:fail(pid+": invalid providers")
  seen=set()
  for f in d["files"]:
   if set(f)!={"source","destination","strategy"}:fail(pid+": invalid file mapping")
   src,dst=f["source"],f["destination"]
   if not safe(src) or not (folder/src).is_file():fail(pid+": invalid source "+src)
   if not safe(dst) or not dst.startswith(".ai/vendor/"):fail(pid+": destination outside .ai/vendor")
   if f["strategy"] not in ("create-if-missing","replace-if-unmodified"):fail(pid+": invalid strategy")
   if dst in seen:fail(pid+": duplicate destination")
   seen.add(dst)
  if "readsFromFrontend" in d:
   if "frontend" not in dep.get("packs",[]):fail(pid+": missing frontend dependency")
   for pat in d["readsFromFrontend"]:
    if not list((ROOT/reg["frontend"]).glob(pat)):fail(pid+": missing frontend file contract "+pat)
  projection_destinations=set()
  for projection in d.get("projections",[]):
   if set(projection)-{"provider","kind","source","destination","strategy","includeKeys"} or not {"provider","kind","source","destination","strategy"}<=set(projection):fail(pid+": invalid projection fields")
   if projection["provider"]!="claude":fail(pid+": unsupported projection provider")
   src=projection["source"];dst=projection["destination"];kind=projection["kind"];strategy=projection["strategy"]
   if not safe(src) or not (folder/src).is_file():fail(pid+": invalid projection source "+src)
   if not safe(dst) or not dst.startswith(".claude/"):fail(pid+": projection destination must stay under .claude/")
   if kind=="agent":
    if not dst.startswith(".claude/agents/") or strategy!="create-if-missing" or "includeKeys" in projection:fail(pid+": invalid Claude agent projection")
   elif kind=="settings":
    if dst!=".claude/settings.json" or strategy!="json-merge-if-unmodified" or projection.get("includeKeys")!=["hooks"]:fail(pid+": settings projection must be hooks-only and target .claude/settings.json")
    fragment=read(folder/src)
    if not isinstance(fragment,dict) or not isinstance(fragment.get("hooks"),dict):fail(pid+": settings projection source must contain an object-valued hooks key")
    for event,groups in fragment["hooks"].items():
     if event!="Stop" or not isinstance(groups,list):fail(pid+": only the Stop reminder hook may be projected")
     for group in groups:
      if not isinstance(group,dict) or set(group)!={"hooks"} or not isinstance(group["hooks"],list):fail(pid+": invalid Stop hook group")
      for hook in group["hooks"]:
       command=hook.get("command") if isinstance(hook,dict) else None
       if not isinstance(hook,dict) or set(hook)!={"type","command"} or hook.get("type")!="command" or not isinstance(command,str) or not re.fullmatch(r"echo '[A-Za-z0-9 .,/:_-]+'",command):fail(pid+": only a static echo reminder hook may be projected")
   else:fail(pid+": unsupported projection kind")
   if dst in projection_destinations:fail(pid+": duplicate projection destination")
   projection_destinations.add(dst)
  manifests[pid]=d
 visiting=set();visited=set()
 def visit(pid):
  if pid in visiting:fail("dependency cycle at "+pid)
  if pid in visited:return
  visiting.add(pid)
  for x in manifests[pid]["dependencies"].get("packs",[]):visit(x)
  visiting.remove(pid);visited.add(pid)
 for pid in manifests:visit(pid)
 if "production-engineering" in reg:fail("production-engineering is not ready to register")
 print("Validated packs: "+", ".join(sorted(manifests)))
if __name__=="__main__":main()
