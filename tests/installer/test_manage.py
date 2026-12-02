#!/usr/bin/env python3
"""Integration tests for the safe installer using a temporary template repository."""
import json,os,subprocess,tempfile,unittest
from pathlib import Path
SCRIPT=Path(__file__).resolve().parents[2]/"installer"/"manage.py"
class InstallerTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  (self.root/"registry").mkdir();(self.root/"packs/base").mkdir(parents=True);(self.root/"packs/addon").mkdir(parents=True)
  (self.root/"registry/packs.json").write_text(json.dumps({"base":"packs/base","addon":"packs/addon"}))
  for pid,deps in (("base",[]),("addon",["base"])):
   d=self.root/"packs"/pid;(d/"payload.txt").write_text(pid+" content")
   (d/"manifest.json").write_text(json.dumps({"id":pid,"version":"1.0.0","dependencies":{"packs":deps},"files":[{"source":"payload.txt","destination":f".ai/vendor/packs/{pid}/payload.txt","strategy":"replace-if-unmodified"}]}))
  self.target=self.root/"target";self.target.mkdir()
 def tearDown(self):self.tmp.cleanup()
 def runcli(self,*args,ok=True):
  env=dict(os.environ,AI_TEMPLATE_ROOT=str(self.root));r=subprocess.run(["python3",str(SCRIPT),*map(str,args)],env=env,text=True,capture_output=True)
  if ok and r.returncode:self.fail(r.stdout+r.stderr)
  if not ok and not r.returncode:self.fail("Expected failure")
  return r
 def test_dependency_resolution_dry_run(self):
  r=self.runcli("install",self.target,"addon");self.assertIn("base -> addon",r.stdout);self.assertFalse((self.target/".ai").exists())
 def test_install_lock_and_content(self):
  self.runcli("install",self.target,"addon","--apply");lock=json.loads((self.target/".ai/lock.json").read_text());self.assertEqual(set(lock["packs"]),{"base","addon"})
 def test_modified_file_is_conflict_without_overwrite(self):
  self.runcli("install",self.target,"base","--apply");p=self.target/".ai/vendor/packs/base/payload.txt";p.write_text("custom")
  r=self.runcli("install",self.target,"base","--apply",ok=False);self.assertIn("Conflicts",r.stdout);self.assertEqual(p.read_text(),"custom")
 def test_unowned_existing_file_is_not_overwritten(self):
  p=self.target/".ai/vendor/packs/base/payload.txt";p.parent.mkdir(parents=True);p.write_text("project data")
  self.runcli("install",self.target,"base","--apply",ok=False);self.assertEqual(p.read_text(),"project data")
 def test_rollback_removes_new_files(self):
  self.runcli("install",self.target,"base","--apply");p=self.target/".ai/vendor/packs/base/payload.txt";self.runcli("rollback",self.target)
  self.assertFalse(p.exists());self.assertFalse((self.target/".ai/lock.json").exists())
 def test_path_traversal_rejected(self):
  p=self.root/"packs/base/manifest.json";d=json.loads(p.read_text());d["files"][0]["destination"]="../../escape";p.write_text(json.dumps(d))
  r=self.runcli("plan",self.target,"base",ok=False);self.assertIn("Unsafe relative path",r.stderr)
 def test_reinstall_is_idempotent(self):
  self.runcli("install",self.target,"base","--apply")
  r=self.runcli("install",self.target,"base","--apply")
  self.assertIn("Nothing to apply",r.stdout)
  self.assertEqual(len(list((self.target/".ai/backups").iterdir())),1)
 def test_rollback_refuses_post_install_edit_without_partial_restore(self):
  self.runcli("install",self.target,"addon","--apply")
  base=self.target/".ai/vendor/packs/base/payload.txt";addon=self.target/".ai/vendor/packs/addon/payload.txt"
  addon.write_text("my local change");lock_before=(self.target/".ai/lock.json").read_bytes()
  r=self.runcli("rollback",self.target,ok=False)
  self.assertIn("Rollback conflict",r.stderr);self.assertEqual(addon.read_text(),"my local change")
  self.assertEqual(base.read_text(),"base content");self.assertEqual((self.target/".ai/lock.json").read_bytes(),lock_before)
 def test_rollback_refuses_modified_lockfile(self):
  self.runcli("install",self.target,"base","--apply")
  lock=self.target/".ai/lock.json";lock.write_text(lock.read_text()+" ")
  r=self.runcli("rollback",self.target,ok=False)
  self.assertIn("project lockfile changed",r.stderr)
  self.assertTrue((self.target/".ai/vendor/packs/base/payload.txt").is_file())
 def test_rollback_restores_previous_managed_version(self):
  source=self.root/"packs/base/payload.txt";self.runcli("install",self.target,"base","--apply")
  source.write_text("base v2");self.runcli("install",self.target,"base","--apply")
  dest=self.target/".ai/vendor/packs/base/payload.txt";self.assertEqual(dest.read_text(),"base v2")
  self.runcli("rollback",self.target);self.assertEqual(dest.read_text(),"base content")

 def test_registered_multi_agent_pack_install_and_rollback(self):
  # Exercise the real registered pack against a temporary target, not a mocked catalog.
  env=dict(os.environ,AI_TEMPLATE_ROOT=str(SCRIPT.parents[1]))
  def run_real(*args):
   r=subprocess.run(["python3",str(SCRIPT),*map(str,args)],env=env,text=True,capture_output=True)
   if r.returncode:self.fail(r.stdout+r.stderr)
   return r
  self.assertIn("multi-agent-orchestration",run_real("plan",self.target,"multi-agent-orchestration").stdout)
  run_real("install",self.target,"multi-agent-orchestration","--apply")
  pack_root=self.target/".ai/vendor/packs/multi-agent-orchestration"
  expected={"README.md","team-operating-model.md","benchmark-protocol.md","research-assessment.md","roadmap.md","hermes-runtime-integration.md"}
  self.assertEqual({p.name for p in pack_root.iterdir()},expected)
  lock=json.loads((self.target/".ai/lock.json").read_text())
  self.assertIn("multi-agent-orchestration",lock["packs"])
  run_real("rollback",self.target)
  self.assertFalse(any((pack_root/name).exists() for name in expected))
  self.assertFalse((self.target/".ai/lock.json").exists())
 def test_symlinked_vendor_directory_is_rejected(self):
  outside=self.root/"outside";outside.mkdir()
  vendor=self.target/".ai/vendor";vendor.parent.mkdir();vendor.symlink_to(outside,target_is_directory=True)
  r=self.runcli("plan",self.target,"base",ok=False);self.assertIn("Refusing symlink",r.stderr)
class ProductionEngineeringPackTests(unittest.TestCase):
 def test_real_pack_plan_install_status_and_rollback(self):
  repo_root=SCRIPT.parents[1]
  manifest=json.loads((repo_root/"packs/production-engineering/manifest.json").read_text())
  with tempfile.TemporaryDirectory() as td:
   target=Path(td)
   env=dict(os.environ,AI_TEMPLATE_ROOT=str(repo_root))
   def run(*args):
    result=subprocess.run(["python3",str(SCRIPT),*map(str,args)],env=env,text=True,capture_output=True)
    if result.returncode:
     self.fail(result.stdout+result.stderr)
    return result
   plan=run("plan",target,"production-engineering")
   self.assertIn("Resolved packs: production-engineering",plan.stdout)
   self.assertFalse((target/".ai").exists())
   dry=run("install",target,"production-engineering")
   self.assertIn("Dry run only",dry.stdout)
   self.assertFalse((target/".ai").exists())
   applied=run("install",target,"production-engineering","--apply")
   self.assertIn(f"Applied {len(manifest['files'])} file changes",applied.stdout)
   installed=target/".ai/vendor/packs/production-engineering"
   self.assertTrue((installed/"START-HERE.md").is_file())
   self.assertTrue((installed/"agents/backend-developer.md").is_file())
   self.assertTrue((installed/"workflows/incident-response.md").is_file())
   lock=json.loads((target/".ai/lock.json").read_text())
   self.assertEqual(lock["packs"]["production-engineering"]["version"],manifest["version"])
   self.assertEqual(len(lock["files"]),len(manifest["files"]))
   status=run("status",target)
   self.assertIn('"production-engineering"',status.stdout)
   run("rollback",target)
   self.assertFalse((target/".ai/lock.json").exists())
   self.assertFalse((installed/"START-HERE.md").exists())

if __name__=="__main__":unittest.main()
