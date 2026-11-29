#!/usr/bin/env python3
"""Portable, credential-safe machine profiles for the Claude Code AI kit."""
from __future__ import annotations
import argparse, hashlib, io, json, os, platform, re, shutil, sys, tarfile, tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_PROFILE=ROOT/"profiles"/"claude-max.json"
MAX_MEMBER_SIZE=256*1024
SENSITIVE_FIELDS={"token","access_token","refresh_token","secret","secrets","password","credential","credentials","api_key","apikey","private_key","cookie","cookies","session","session_token","session_data","oauth_token","oauth_state"}
SECRET_VALUE=re.compile(r"(sk-ant-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{12,})")

class MachineError(Exception): pass

def canonical(value):
    return (json.dumps(value,indent=2,sort_keys=True)+"\n").encode()

def sha(data): return hashlib.sha256(data).hexdigest()

def reject_secrets(value,path="$"):
    if isinstance(value,dict):
        for key,item in value.items():
            normalized=re.sub(r"([a-z0-9])([A-Z])",r"\\1_\\2",str(key)).lower().replace("-","_")\n            if normalized in SENSITIVE_FIELDS: raise MachineError(f"Secret-like field is not portable: {path}.{key}")
            reject_secrets(item,f"{path}.{key}")
    elif isinstance(value,list):
        for i,item in enumerate(value): reject_secrets(item,f"{path}[{i}]")
    elif isinstance(value,str) and SECRET_VALUE.search(value):
        raise MachineError(f"Credential-like value is not portable: {path}")

def validate_profile(p):
    required={"schemaVersion","id","name","provider","authentication","execution","roles","integrations"}
    if not isinstance(p,dict) or set(p)!=required: raise MachineError("Profile fields do not match the supported schema")
    if p["schemaVersion"]!=1: raise MachineError("Unsupported profile schemaVersion")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,62}",str(p["id"])): raise MachineError("Invalid profile id")
    if not isinstance(p["name"],str) or not p["name"].strip(): raise MachineError("Profile name is required")
    if p["provider"]!={"runtime":"claude-code","planFamily":"max"}: raise MachineError("Only Claude Code with a Max plan profile is supported")
    if p["authentication"]!={"mode":"local-interactive","transfer":"never"}: raise MachineError("Authentication must remain local and non-transferable")
    e=p["execution"]; keys={"defaultAutonomy","maxConcurrentSessions","subagents","agentTeams","worktrees","humanApprovalFor"}
    if not isinstance(e,dict) or set(e)!=keys: raise MachineError("Invalid execution settings")
    if e["defaultAutonomy"] not in {"supervised","semi-autonomous","highly-autonomous"}: raise MachineError("Invalid autonomy mode")
    if not isinstance(e["maxConcurrentSessions"],int) or isinstance(e["maxConcurrentSessions"],bool) or not 1<=e["maxConcurrentSessions"]<=4: raise MachineError("maxConcurrentSessions must be between 1 and 4")
    if any(not isinstance(e[k],bool) for k in ("subagents","agentTeams","worktrees")): raise MachineError("Execution flags must be boolean")
    if not isinstance(e["humanApprovalFor"],list) or not e["humanApprovalFor"] or not all(isinstance(x,str) and x for x in e["humanApprovalFor"]): raise MachineError("humanApprovalFor must be a non-empty string list")
    role_names={"orchestrator","planner","explorer","developer","tester","reviewer"}
    if not isinstance(p["roles"],dict) or set(p["roles"])!=role_names or any(v!="inherit" for v in p["roles"].values()): raise MachineError("All roles must inherit locally configured Claude model selection")
    if p["integrations"]!={"skills":"discover-from-kit-and-project","mcp":"project-scoped-allowlist","instructions":"shared-core-with-claude-bridge"}: raise MachineError("Unsupported integration policy")
    reject_secrets(p)
    return p

def load_profile(path):
    try: return validate_profile(json.loads(Path(path).read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError) as exc: raise MachineError(f"Cannot read profile {path}: {exc}") from exc

def machine_facts():
    return {"os":platform.system().lower(),"osRelease":platform.release(),"architecture":platform.machine().lower(),"python":platform.python_version(),"git":shutil.which("git"),"claude":shutil.which("claude")}

def doctor(profile_path):
    p=load_profile(profile_path); facts=machine_facts()
    checks={"profileValid":True,"gitAvailable":bool(facts["git"]),"claudeCodeAvailable":bool(facts["claude"]),"authentication":"not-inspected"}
    return {"profile":p["id"],"machine":facts,"checks":checks},checks["gitAvailable"] and checks["claudeCodeAvailable"]

def create_bundle(profile_path,output_path):
    p=load_profile(profile_path); data=canonical(p)
    manifest={"formatVersion":1,"createdAt":datetime.now(timezone.utc).isoformat(),"profileId":p["id"],"files":{"profile.json":{"sha256":sha(data),"size":len(data)}},"excluded":["OAuth tokens","Claude sessions","API keys","environment variables","SSH keys","MCP secrets","machine paths"]}
    output_path=Path(output_path); output_path.parent.mkdir(parents=True,exist_ok=True)
    with tarfile.open(output_path,"w:gz") as archive:
        for name,content in (("manifest.json",canonical(manifest)),("profile.json",data)):
            info=tarfile.TarInfo(name); info.size=len(content); info.mode=0o600; archive.addfile(info,io.BytesIO(content))
    return manifest

def read_bundle(path):
    try:
        with tarfile.open(path,"r:gz") as archive:
            members=archive.getmembers(); names=[m.name for m in members]
            if len(names)!=2 or set(names)!={"manifest.json","profile.json"}: raise MachineError("Bundle must contain exactly manifest.json and profile.json")
            data={}
            for m in members:
                if not m.isfile() or m.size<0 or m.size>MAX_MEMBER_SIZE: raise MachineError("Unsupported or oversized bundle entry")
                stream=archive.extractfile(m)
                if stream is None: raise MachineError("Cannot read bundle entry")
                data[m.name]=stream.read(MAX_MEMBER_SIZE+1)
                if len(data[m.name])!=m.size: raise MachineError("Bundle entry size mismatch")
    except (OSError,tarfile.TarError) as exc: raise MachineError(f"Cannot read bundle: {exc}") from exc
    try: manifest=json.loads(data["manifest.json"]); p=json.loads(data["profile.json"])
    except (json.JSONDecodeError,UnicodeDecodeError) as exc: raise MachineError("Bundle contains invalid JSON") from exc
    expected=manifest.get("files",{}).get("profile.json",{})
    if manifest.get("formatVersion")!=1 or expected.get("sha256")!=sha(data["profile.json"]) or expected.get("size")!=len(data["profile.json"]): raise MachineError("Bundle version or checksum is invalid")
    validate_profile(p)
    if manifest.get("profileId")!=p["id"]: raise MachineError("Profile id does not match manifest")
    return p

def install_bundle(bundle,config_dir,overwrite=False):
    p=read_bundle(bundle); config_dir=Path(config_dir)
    if config_dir.is_symlink(): raise MachineError("Refusing symlinked config directory")
    config_dir.mkdir(parents=True,exist_ok=True); dest=config_dir/(p["id"]+".json")
    if dest.is_symlink(): raise MachineError("Refusing symlinked profile")
    if dest.exists() and not overwrite: raise MachineError(f"Profile exists: {dest}; pass --overwrite explicitly")
    if dest.exists():
        stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        shutil.copy2(dest,dest.with_name(dest.name+"."+stamp+".bak"))
    fd,tmp=tempfile.mkstemp(prefix=".profile-",dir=config_dir)
    try:
        with os.fdopen(fd,"wb") as f: f.write(canonical(p)); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,dest)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return dest

def default_config_dir():
    return Path(os.environ.get("XDG_CONFIG_HOME",Path.home()/".config"))/"ai-dev-kit"/"profiles"

def main():
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("detect")
    d=sub.add_parser("doctor"); d.add_argument("--profile",type=Path,default=DEFAULT_PROFILE)
    e=sub.add_parser("export"); e.add_argument("--profile",type=Path,default=DEFAULT_PROFILE); e.add_argument("--output",type=Path,required=True)
    i=sub.add_parser("import"); i.add_argument("bundle",type=Path); i.add_argument("--config-dir",type=Path,default=default_config_dir()); i.add_argument("--overwrite",action="store_true")
    a=parser.parse_args()
    try:
        if a.command=="detect": print(json.dumps(machine_facts(),indent=2)); return 0
        if a.command=="doctor":
            report,ready=doctor(a.profile); print(json.dumps(report,indent=2)); return 0 if ready else 1
        if a.command=="export":
            m=create_bundle(a.profile,a.output); print(json.dumps({"bundle":str(a.output),"profile":m["profileId"],"credentialsIncluded":False},indent=2)); return 0
        dest=install_bundle(a.bundle,a.config_dir,a.overwrite); print(json.dumps({"installedProfile":str(dest),"authentication":"must-login-locally"},indent=2)); return 0
    except MachineError as exc: print("ERROR: "+str(exc),file=sys.stderr); return 2

if __name__=="__main__": raise SystemExit(main())
