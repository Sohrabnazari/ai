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
 def test_symlinked_vendor_directory_is_rejected(self):
  outside=self.root/"outside";outside.mkdir()
  vendor=self.target/".ai/vendor";vendor.parent.mkdir();vendor.symlink_to(outside,target_is_directory=True)
  r=self.runcli("plan",self.target,"base",ok=False);self.assertIn("Refusing symlink",r.stderr)
 def test_agent_intelligence_pack_installs_registered_content(self):
  env=dict(os.environ,AI_TEMPLATE_ROOT=str(SCRIPT.parents[1]))
  result=subprocess.run(["python3",str(SCRIPT),"install",str(self.target),"agent-intelligence","--apply"],env=env,text=True,capture_output=True)
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)
  expected=[
   ".ai/vendor/packs/agent-intelligence/agents/engineering-coordinator.json",
   ".ai/vendor/packs/agent-intelligence/agents/implementation-worker.json",
   ".ai/vendor/packs/agent-intelligence/workflows/feature-delivery.json",
   ".ai/vendor/packs/agent-intelligence/policies/anti-jobs.md",
   ".ai/vendor/packs/agent-intelligence/docs/observability.md",
   ".ai/vendor/packs/agent-intelligence/templates/agent-profile.template.json",
  ]
  for path in expected:self.assertTrue((self.target/path).is_file(),path)
  lock=json.loads((self.target/".ai/lock.json").read_text())
  self.assertIn("agent-intelligence",lock["packs"])
 def test_agent_intelligence_pack_dry_run_does_not_write(self):
  env=dict(os.environ,AI_TEMPLATE_ROOT=str(SCRIPT.parents[1]))
  result=subprocess.run(["python3",str(SCRIPT),"install",str(self.target),"agent-intelligence"],env=env,text=True,capture_output=True)
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)
  self.assertIn("Dry run only",result.stdout)
  self.assertFalse((self.target/".ai").exists())
if __name__=="__main__":unittest.main()
