#!/usr/bin/env python3
"""Provider-neutral benchmark runner with fresh detached Git worktrees and argv-only adapters."""
from __future__ import annotations
import argparse,csv,datetime as dt,json,math,os,random,statistics,subprocess,sys,tempfile,time,uuid
from pathlib import Path
FAILURE_CLASSES={"model/agent","provider/runtime","harness","environment/repository","coordination/integration","human/process"}
SAFE_ENV=("PATH","HOME","TMPDIR","TEMP","TMP","LANG","LC_ALL","TERM","CI")
FIELDS={"provider","model_id","runtime_version","orchestrator_runtime","orchestrator_version","delegation_backend","plugin_versions","parent_model","child_models","max_children","max_spawn_depth","worktree_backend","worktree_isolation_verified","input_tokens","output_tokens","cost_usd","acceptance_pass","human_interventions","rework_count","integration_failures","defect_count","failure_class","notes"}
class BenchmarkError(Exception): pass
def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read_json(path):
 try:return json.loads(Path(path).read_text(encoding="utf-8"))
 except Exception as e:raise BenchmarkError(f"Cannot read JSON {path}: {e}") from e
def write_json(path,obj):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def validate_plan(p):
 e=[]
 if not isinstance(p,dict):return ["Plan must be an object."]
 if p.get("schema_version")!=1:e.append("schema_version must be 1.")
 if not isinstance(p.get("benchmark_id"),str) or not p["benchmark_id"].strip():e.append("benchmark_id must be non-empty.")
 tasks=p.get("tasks");configs=p.get("configurations")
 if not isinstance(tasks,list) or not tasks:e.append("tasks must be a non-empty array.");tasks=[]
 if not isinstance(configs,list) or len(configs)<2:e.append("configurations must contain at least two entries.");configs=[]
 if not isinstance(p.get("repetitions",5),int) or p.get("repetitions",5)<1:e.append("repetitions must be >= 1.")
 if not isinstance(p.get("randomize_order",True),bool):e.append("randomize_order must be boolean.")
 seen=set()
 for i,t in enumerate(tasks):
  if not isinstance(t,dict):e.append(f"tasks[{i}] must be an object.");continue
  tid=t.get("task_id")
  if not isinstance(tid,str) or not tid.strip() or tid in seen:e.append(f"tasks[{i}].task_id must be unique and non-empty.")
  else:seen.add(tid)
  if not isinstance(t.get("prompt"),str) or not t["prompt"].strip():e.append(f"tasks[{i}].prompt must be non-empty.")
  if not isinstance(t.get("acceptance_criteria",[]),list):e.append(f"tasks[{i}].acceptance_criteria must be an array.")
  checks=t.get("verification",[])
  if not isinstance(checks,list):e.append(f"tasks[{i}].verification must be an array.");checks=[]
  for j,c in enumerate(checks):
   if not isinstance(c,dict) or not isinstance(c.get("argv"),list) or not c["argv"] or not all(isinstance(x,str) for x in c["argv"]):e.append(f"tasks[{i}].verification[{j}].argv must be a non-empty string array.")
 seen=set()
 for i,c in enumerate(configs):
  if not isinstance(c,dict):e.append(f"configurations[{i}] must be an object.");continue
  cid=c.get("config_id")
  if not isinstance(cid,str) or not cid.strip() or cid in seen:e.append(f"configurations[{i}].config_id must be unique and non-empty.")
  else:seen.add(cid)
  if not isinstance(c.get("argv"),list) or not c["argv"] or not all(isinstance(x,str) for x in c["argv"]):e.append(f"configurations[{i}].argv must be a string array; shell strings are forbidden.")
  if not isinstance(c.get("pass_env",[]),list) or not all(isinstance(x,str) and x for x in c.get("pass_env",[])):e.append(f"configurations[{i}].pass_env must be an array.")
  if not isinstance(c.get("timeout_seconds",3600),int) or c.get("timeout_seconds",3600)<1:e.append(f"configurations[{i}].timeout_seconds must be >= 1.")
 return e
def git(repo,*args,check=True):
 r=subprocess.run(["git",*args],cwd=repo,text=True,capture_output=True,check=False)
 if check and r.returncode:raise BenchmarkError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
 return r
def resolve_base(repo,ref):return git(repo,"rev-parse","--verify",f"{ref}^{{commit}}").stdout.strip()
def expand(argv,values):
 class Strict(dict):
  def __missing__(self,k):raise BenchmarkError(f"Unsupported placeholder: {{{k}}}")
 try:return [x.format_map(Strict(values)) for x in argv]
 except (KeyError,ValueError) as e:raise BenchmarkError(f"Cannot expand argv: {e}") from e
def make_env(pass_env,extra):
 env={k:os.environ[k] for k in SAFE_ENV if k in os.environ}
 for k in pass_env:
  if k not in os.environ:raise BenchmarkError(f"Requested pass_env variable is not set: {k}")
  env[k]=os.environ[k]
 env.update(extra);return env
def load_jsonl(path):
 p=Path(path)
 if not p.exists():return []
 rows=[]
 for n,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1):
  if line.strip():
   try:x=json.loads(line)
   except Exception as e:raise BenchmarkError(f"Invalid JSONL {p}:{n}: {e}") from e
   if not isinstance(x,dict):raise BenchmarkError(f"Expected object at {p}:{n}")
   rows.append(x)
 return rows
def append_jsonl(path,row):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("a",encoding="utf-8") as f:f.write(json.dumps(row,sort_keys=True)+"\n")
def read_adapter_result(path):
 if not Path(path).exists():return {}
 x=read_json(path)
 if not isinstance(x,dict):raise BenchmarkError("Adapter result must be an object.")
 extra=set(x)-FIELDS
 if extra:raise BenchmarkError("Unsupported adapter result fields: "+", ".join(sorted(extra)))
 for k in ("input_tokens","output_tokens","human_interventions","rework_count","integration_failures","defect_count","max_children","max_spawn_depth"):
  if k in x and x[k] is not None and (not isinstance(x[k],int) or x[k]<0):raise BenchmarkError(f"{k} must be a non-negative integer or null.")
 if "cost_usd" in x and x["cost_usd"] is not None and (not isinstance(x["cost_usd"],(int,float)) or x["cost_usd"]<0):raise BenchmarkError("cost_usd must be non-negative or null.")
 for k in ("acceptance_pass","worktree_isolation_verified"):
  if k in x and x[k] is not None and not isinstance(x[k],bool):raise BenchmarkError(f"{k} must be boolean or null.")
 if x.get("failure_class") is not None and x["failure_class"] not in FAILURE_CLASSES:raise BenchmarkError("Invalid failure_class.")
 return x
def run_one(repo,base,task,config,out):
 rid=str(uuid.uuid4());rd=out/"runs"/rid;rd.mkdir(parents=True,exist_ok=False);wt=Path(tempfile.gettempdir())/f"ai-benchmark-{rid}"
 task_file=rd/"task.json";result_file=rd/"adapter-result.json"
 write_json(task_file,{"task_id":task["task_id"],"prompt":task["prompt"],"acceptance_criteria":task.get("acceptance_criteria",[]),"base_commit":base})
 started=now();clock=time.monotonic();exit_code=None;timed_out=False;error=None;checks=[]
 vals={"task_id":task["task_id"],"config_id":config["config_id"],"run_id":rid,"base_commit":base,"worktree":str(wt),"run_dir":str(rd),"task_file":str(task_file),"result_file":str(result_file)}
 try:
  git(repo,"worktree","add","--detach",str(wt),base)
  env=make_env(config.get("pass_env",[]),{"BENCHMARK_TASK_ID":task["task_id"],"BENCHMARK_CONFIG_ID":config["config_id"],"BENCHMARK_RUN_ID":rid,"BENCHMARK_BASE_COMMIT":base,"BENCHMARK_WORKTREE":str(wt),"BENCHMARK_RUN_DIR":str(rd),"BENCHMARK_TASK_FILE":str(task_file),"BENCHMARK_RESULT_FILE":str(result_file)})
  try:
   p=subprocess.run(expand(config["argv"],vals),cwd=wt,env=env,text=True,capture_output=True,timeout=config.get("timeout_seconds",3600),check=False)
   exit_code=p.returncode;(rd/"stdout.log").write_text(p.stdout,encoding="utf-8");(rd/"stderr.log").write_text(p.stderr,encoding="utf-8")
  except subprocess.TimeoutExpired as e:
   timed_out=True;error=f"Timed out after {config.get('timeout_seconds',3600)} seconds."
   (rd/"stdout.log").write_text(e.stdout.decode() if isinstance(e.stdout,bytes) else (e.stdout or ""),encoding="utf-8")
   (rd/"stderr.log").write_text(e.stderr.decode() if isinstance(e.stderr,bytes) else (e.stderr or ""),encoding="utf-8")
  except OSError as e:error=str(e);exit_code=127
  if exit_code==0 and not timed_out:
   for i,v in enumerate(task.get("verification",[])):
    try:
     p=subprocess.run(expand(v["argv"],vals),cwd=wt,env=env,text=True,capture_output=True,timeout=v.get("timeout_seconds",600),check=False)
     checks.append({"name":v.get("name",f"check-{i+1}"),"exit_code":p.returncode,"passed":p.returncode==0})
     (rd/f"verification-{i+1}.stdout.log").write_text(p.stdout,encoding="utf-8");(rd/f"verification-{i+1}.stderr.log").write_text(p.stderr,encoding="utf-8")
    except (subprocess.TimeoutExpired,OSError) as e:checks.append({"name":v.get("name",f"check-{i+1}"),"exit_code":None,"passed":False,"error":str(e)})
  git(repo,"-C",str(wt),"add","-N","-A",check=False)
  diff=git(repo,"-C",str(wt),"diff","--binary",base,check=False);(rd/"result.patch").write_text(diff.stdout,encoding="utf-8")
  status=git(repo,"-C",str(wt),"status","--short",check=False);(rd/"git-status.txt").write_text(status.stdout,encoding="utf-8")
 except BenchmarkError as e:error=str(e);exit_code=exit_code if exit_code is not None else 126
 finally:
  if wt.exists():git(repo,"worktree","remove","--force",str(wt),check=False);git(repo,"worktree","prune",check=False)
 try:data=read_adapter_result(result_file)
 except BenchmarkError as e:data={};error=error or str(e)
 verification_pass=(bool(checks) and all(x["passed"] for x in checks)) if task.get("verification") else None
 failure=data.get("failure_class")
 if timed_out or exit_code not in (0,None):failure=failure or "provider/runtime"
 if error and exit_code==126:failure="harness"
 row={"run_id":rid,"task_id":task["task_id"],"configuration":config["config_id"],"base_commit":base,
 "provider":data.get("provider"),"model_id":data.get("model_id"),"runtime_version":data.get("runtime_version"),
 "orchestrator_runtime":data.get("orchestrator_runtime"),"orchestrator_version":data.get("orchestrator_version"),
 "delegation_backend":data.get("delegation_backend"),"plugin_versions":data.get("plugin_versions"),"parent_model":data.get("parent_model"),"child_models":data.get("child_models"),
 "max_children":data.get("max_children"),"max_spawn_depth":data.get("max_spawn_depth"),"worktree_backend":data.get("worktree_backend"),"worktree_isolation_verified":data.get("worktree_isolation_verified"),
 "started_at":started,"finished_at":now(),"wall_clock_seconds":round(time.monotonic()-clock,3),"input_tokens":data.get("input_tokens"),"output_tokens":data.get("output_tokens"),"cost_usd":data.get("cost_usd"),
 "exit_code":exit_code,"timed_out":timed_out,"acceptance_pass":data.get("acceptance_pass"),"verification_pass":verification_pass,"human_interventions":data.get("human_interventions"),
 "rework_count":data.get("rework_count"),"integration_failures":data.get("integration_failures"),"defect_count":data.get("defect_count"),"failure_class":failure,"process_error":error,"verification":checks,"artifact_uri":str(rd)}
 write_json(rd/"run.json",row);append_jsonl(out/"runs.jsonl",row);return row
def run_matrix(repo,plan,out,base,dry=False):
 errors=validate_plan(plan)
 if errors:raise BenchmarkError("Invalid plan:\n- "+"\n- ".join(errors))
 repo=Path(repo).resolve()
 if git(repo,"rev-parse","--git-dir",check=False).returncode:raise BenchmarkError(f"Not a Git repository: {repo}")
 base=resolve_base(repo,base);out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 matrix=[(t,c,n) for t in plan["tasks"] for n in range(1,plan.get("repetitions",5)+1) for c in plan["configurations"]]
 if plan.get("randomize_order",True):random.Random(plan.get("seed",20261129)).shuffle(matrix)
 if dry:
  for t,c,n in matrix:print(f"{t['task_id']} / {c['config_id']} / repetition {n} @ {base}")
  return []
 results=[]
 for i,(t,c,n) in enumerate(matrix,1):
  print(f"[{i}/{len(matrix)}] {t['task_id']} / {c['config_id']} / repetition {n}",flush=True)
  row=run_one(repo,base,t,c,out);row["repetition"]=n;rows=load_jsonl(out/"runs.jsonl");rows[-1]["repetition"]=n
  (out/"runs.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in rows),encoding="utf-8");write_json(out/"runs"/row["run_id"]/"run.json",row);results.append(row)
 return results
def percentile(values,p):
 if not values:return None
 values=sorted(values);return values[max(0,math.ceil(p*len(values))-1)]
def make_report(out):
 out=Path(out);raw=load_jsonl(out/"runs.jsonl");ev={x["run_id"]:x for x in load_jsonl(out/"evaluations.jsonl")};rows=[]
 for r in raw:rows.append({**r,**{k:v for k,v in ev.get(r["run_id"],{}).items() if k!="run_id" and v is not None}})
 summary=[]
 for config in sorted({x["configuration"] for x in rows}):
  group=[x for x in rows if x["configuration"]==config];times=[float(x["wall_clock_seconds"]) for x in group if x.get("wall_clock_seconds") is not None];costs=[float(x["cost_usd"]) for x in group if x.get("cost_usd") is not None]
  accepted=[x["acceptance_pass"] for x in group if isinstance(x.get("acceptance_pass"),bool)];verified=[x["verification_pass"] for x in group if isinstance(x.get("verification_pass"),bool)]
  summary.append({"configuration":config,"runs":len(group),"acceptance_assessed":len(accepted),"acceptance_passed":sum(accepted),"verification_assessed":len(verified),"verification_passed":sum(verified),"median_seconds":round(statistics.median(times),3) if times else None,"p90_seconds":round(percentile(times,.9),3) if times else None,"cost_assessed":len(costs),"median_cost_usd":round(statistics.median(costs),6) if costs else None})
 fields=list(summary[0]) if summary else ["configuration","runs","acceptance_assessed","acceptance_passed","verification_assessed","verification_passed","median_seconds","p90_seconds","cost_assessed","median_cost_usd"]
 with (out/"summary.csv").open("w",newline="",encoding="utf-8") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(summary)
 fmt=lambda x:"not reported" if x is None else str(x)
 lines=["# Multi-agent benchmark report","",f"- Generated: {now()}",f"- Total recorded runs: {len(rows)}","- Missing metrics remain unreported; no values are inferred.","","| Configuration | Runs | Acceptance assessed / passed | Verification assessed / passed | Median seconds | p90 seconds | Cost observations | Median cost (USD) |","|---|---:|---:|---:|---:|---:|---:|---:|"]
 for x in summary:lines.append(f"| {x['configuration']} | {x['runs']} | {x['acceptance_assessed']} / {x['acceptance_passed']} | {x['verification_assessed']} / {x['verification_passed']} | {fmt(x['median_seconds'])} | {fmt(x['p90_seconds'])} | {x['cost_assessed']} | {fmt(x['median_cost_usd'])} |")
 lines+=["","## Recorded run-count chart",""]
 if summary:
  counts=[x["runs"] for x in summary];lines+=["~~~mermaid","xychart-beta",'  title "Recorded benchmark runs by configuration"',"  x-axis ["+", ".join(json.dumps(x["configuration"]) for x in summary)+"]",f'  y-axis "Runs" 0 --> {max(counts) or 1}',"  bar ["+", ".join(map(str,counts))+"]","~~~",""]
 else:lines.append("No runs recorded yet; chart omitted.")
 lines+=["## Interpretation safeguards","","- Do not declare a winner with fewer than five valid repetitions per configuration.","- Compare equivalent task fixtures and immutable base commits.","- Review acceptance, defects, rework, human effort, latency, and total cost together.","- Missing token, cost, and acceptance data are not zero.","- Inspect raw records, evaluations, logs, and patches before making an adoption decision.",""]
 (out/"report.md").write_text("\n".join(lines),encoding="utf-8");return out/"report.md",out/"summary.csv"
def evaluate(args):
 out=Path(args.output_dir);rows=load_jsonl(out/"runs.jsonl")
 if not any(x["run_id"]==args.run_id for x in rows):raise BenchmarkError("Unknown run_id: "+args.run_id)
 if args.failure_class and args.failure_class not in FAILURE_CLASSES:raise BenchmarkError("Invalid failure_class.")
 path=out/"evaluations.jsonl";old=[x for x in load_jsonl(path) if x["run_id"]!=args.run_id]
 old.append({"run_id":args.run_id,"acceptance_pass":None if args.acceptance_pass=="unknown" else args.acceptance_pass=="true","failure_class":args.failure_class,"human_interventions":args.human_interventions,"rework_count":args.rework_count,"integration_failures":args.integration_failures,"defect_count":args.defect_count,"reviewer_notes":args.notes,"evaluated_at":now()})
 path.write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in old),encoding="utf-8");print("Recorded evaluation for "+args.run_id)
def main():
 p=argparse.ArgumentParser(description="Reproducible AI coding workflow benchmark runner.");s=p.add_subparsers(dest="cmd",required=True)
 v=s.add_parser("validate");v.add_argument("plan")
 r=s.add_parser("run");r.add_argument("--repo",default=".");r.add_argument("--plan",required=True);r.add_argument("--base-commit",required=True);r.add_argument("--output-dir",required=True);r.add_argument("--dry-run",action="store_true")
 q=s.add_parser("report");q.add_argument("--output-dir",required=True)
 e=s.add_parser("evaluate");e.add_argument("--output-dir",required=True);e.add_argument("--run-id",required=True);e.add_argument("--acceptance-pass",choices=("true","false","unknown"),default="unknown");e.add_argument("--failure-class",choices=tuple(sorted(FAILURE_CLASSES)));e.add_argument("--human-interventions",type=int,default=0);e.add_argument("--rework-count",type=int,default=0);e.add_argument("--integration-failures",type=int,default=0);e.add_argument("--defect-count",type=int,default=0);e.add_argument("--notes",default="")
 a=p.parse_args()
 try:
  if a.cmd=="validate":
   errors=validate_plan(read_json(a.plan))
   if errors:raise BenchmarkError("Invalid plan:\n- "+"\n- ".join(errors))
   print("Benchmark plan is valid.")
  elif a.cmd=="run":print(f"Recorded {len(run_matrix(a.repo,read_json(a.plan),Path(a.output_dir),a.base_commit,a.dry_run))} run(s).")
  elif a.cmd=="report":
   md,cs=make_report(a.output_dir);print(f"Report: {md}\nCSV: {cs}")
  else:
   if min(a.human_interventions,a.rework_count,a.integration_failures,a.defect_count)<0:raise BenchmarkError("Evaluation counts must be >= 0.")
   evaluate(a)
  return 0
 except BenchmarkError as exc:print("ERROR: "+str(exc),file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
