#!/usr/bin/env python3
"""Dependency-aware installer with hash ownership, dry-run, backup and rollback."""
import argparse,hashlib,json,os,shutil,sys,tempfile
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath
ROOT=Path(os.environ.get("AI_TEMPLATE_ROOT",Path(__file__).resolve().parents[1])).resolve()
LOCK=Path(".ai/lock.json"); BACKUPS=Path(".ai/backups")
class Error(Exception):pass
def sha(b):return hashlib.sha256(b).hexdigest()
def rel(s):
 p=PurePosixPath(s)
 if not s or p.is_absolute() or any(x in ("",".","..") for x in p.parts):raise Error("Unsafe relative path: "+s)
 return Path(*p.parts)
def read(p):
 try:return json.loads(p.read_text())
 except Exception as e:raise Error(f"Cannot read {p}: {e}")
def catalog():
 reg=read(ROOT/"registry/packs.json");out={}
 for pid,r in reg.items():
  folder=(ROOT/r).resolve()
  if folder.parent!=ROOT/"packs":raise Error("Pack path escapes packs/: "+r)
  m=read(folder/"manifest.json")
  if m.get("id")!=pid:raise Error("Manifest ID mismatch: "+pid)
  out[pid]=(folder,m)
 return out
def resolve(requested,cat):
 order=[];visiting=set();done=set()
 def visit(pid):
  if pid not in cat:raise Error("Unknown pack: "+pid)
  if pid in visiting:raise Error("Dependency cycle at "+pid)
  if pid in done:return
  visiting.add(pid)
  for d in cat[pid][1].get("dependencies",{}).get("packs",[]):visit(d)
  visiting.remove(pid);done.add(pid);order.append(pid)
 for x in requested:visit(x)
 return order
def loadlock(target):
 p=target/LOCK
 if not p.exists():return {"schemaVersion":1,"repository":"Sohrabnazari/ai","packs":{},"files":{}}
 d=read(p)
 if d.get("schemaVersion")!=1 or not isinstance(d.get("files"),dict):raise Error("Unsupported lockfile")
 return d
def plan(target,requested):
 cat=catalog();packs=resolve(requested,cat);entries={}
 for pid in packs:
  folder,m=cat[pid]
  for f in m.get("files",[]):
   src=rel(f["source"]);dst=rel(f["destination"])
   if dst.parts[:2]!=(".ai","vendor"):raise Error("Destination must be under .ai/vendor")
   source=(folder/src).resolve()
   if folder.resolve() not in source.parents or not source.is_file():raise Error("Invalid source "+str(src))
   if f["strategy"] not in ("create-if-missing","replace-if-unmodified"):raise Error("Unsupported strategy")
   key=dst.as_posix()
   if key in entries:raise Error("Duplicate destination: "+key)
   entries[key]=(pid,m,source,dst,f["strategy"])
 if (target/".ai").is_symlink():raise Error("Refusing .ai directory symlink")
 lock=loadlock(target);ops=[];conflicts=[]
 for key,(pid,m,source,dst,strategy) in sorted(entries.items()):
  dest=target/dst
  if target.resolve() not in dest.resolve().parents:raise Error("Destination resolves outside target: "+key)
  current=sha(dest.read_bytes()) if dest.is_file() else None
  previous=lock["files"].get(key);source_hash=sha(source.read_bytes())
  if current is None:action="create"
  elif strategy=="create-if-missing":action="skip-existing"
  elif previous and previous.get("installedHash")==current:action="update" if current!=source_hash else "unchanged"
  else:action="conflict";conflicts.append(key)
  ops.append({"path":key,"pack":pid,"version":m["version"],"source":source,"strategy":strategy,"sourceHash":source_hash,"action":action})
 return packs,ops,conflicts,lock
def show(packs,ops,conflicts):
 print("Resolved packs: "+" -> ".join(packs))
 for o in ops:print(f"{o['action']:12} {o['path']} [{o['pack']}]")
 if conflicts:
  print("Conflicts:")
  for x in conflicts:print("  "+x)
  print("No changes will be made; resolve conflicts first.")
def atomic_json(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(prefix=".ai-tmp-",dir=path.parent)
 with os.fdopen(fd,"w") as f:json.dump(data,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
 os.replace(tmp,path)
def apply(target,packs,ops,conflicts,oldlock):
 if conflicts:raise Error("Install aborted due to conflicts")
 changes=[o for o in ops if o["action"] in ("create","update")]
 if not changes:print("Nothing to apply");return
 stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
 backup=target/BACKUPS/stamp;records=[];new=json.loads(json.dumps(oldlock));new["updatedAt"]=stamp
 cat=catalog()
 for p in packs:new["packs"][p]={"version":cat[p][1]["version"]}
 staged=[]
 try:
  for o in changes:
   dst=target/rel(o["path"]);exists=dst.is_file()
   records.append({"path":o["path"],"existed":exists})
   if exists:
    b=backup/rel(o["path"]);b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,b)
   dst.parent.mkdir(parents=True,exist_ok=True)
   fd,tmp=tempfile.mkstemp(prefix=".ai-install-",dir=dst.parent)
   with os.fdopen(fd,"wb") as f:f.write(o["source"].read_bytes());f.flush();os.fsync(f.fileno())
   staged.append((Path(tmp),dst,o))
  (backup/"backup.json").parent.mkdir(parents=True,exist_ok=True)
  (backup/"backup.json").write_text(json.dumps({"createdAt":stamp,"files":records,"previousLock":oldlock},indent=2)+"\n")
  for tmp,dst,o in staged:
   os.replace(tmp,dst)
   new["files"][o["path"]]={"pack":o["pack"],"version":o["version"],"strategy":o["strategy"],"installedHash":o["sourceHash"]}
  atomic_json(target/LOCK,new)
  print(f"Applied {len(changes)} file changes. Backup: {backup}")
 except Exception:
  for tmp,_,_ in staged:tmp.unlink(missing_ok=True)
  for rec in reversed(records):
   dst=target/rel(rec["path"]);b=backup/rel(rec["path"])
   if rec["existed"] and b.is_file():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(b,dst)
   elif not rec["existed"]:dst.unlink(missing_ok=True)
  atomic_json(target/LOCK,oldlock)
  raise
def rollback(target):
 dirs=sorted(p for p in (target/BACKUPS).iterdir() if p.is_dir() and (p/"backup.json").is_file()) if (target/BACKUPS).exists() else []
 if not dirs:raise Error("No backup available")
 folder=dirs[-1];data=read(folder/"backup.json")
 for r in reversed(data["files"]):
  dst=target/rel(r["path"]);b=folder/rel(r["path"])
  if r["existed"]:
   if not b.is_file():raise Error("Incomplete backup: "+str(b))
   dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(b,dst)
  else:dst.unlink(missing_ok=True)
 atomic_json(target/LOCK,data["previousLock"])
 print("Rolled back "+str(folder))
def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
 for name in ("plan","install"):
  q=sub.add_parser(name);q.add_argument("target",type=Path);q.add_argument("packs",nargs="+");q.add_argument("--apply",action="store_true")
 q=sub.add_parser("status");q.add_argument("target",type=Path)
 q=sub.add_parser("rollback");q.add_argument("target",type=Path)
 a=p.parse_args();target=a.target.resolve()
 if not target.is_dir() or target==ROOT:raise Error("Target must be an existing directory, not the template repository")
 if a.cmd in ("plan","install"):
  packs,ops,conflicts,lock=plan(target,a.packs);show(packs,ops,conflicts)
  if a.cmd=="install":
   if not a.apply:print("Dry run only. Add --apply to write files.")
   else:apply(target,packs,ops,conflicts,lock)
 elif a.cmd=="status":print(json.dumps(loadlock(target),indent=2))
 else:rollback(target)
if __name__=="__main__":
 try:main()
 except Error as e:print("ERROR: "+str(e),file=sys.stderr);sys.exit(2)
