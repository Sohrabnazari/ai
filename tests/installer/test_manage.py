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
  self.runcli("install",self.target,"base","--apply");p=self.target/".ai/vendor/packs/base/payload.txt";self.runcli("rollback",self.target);self.assertFalse(p.exists())
 def test_path_traversal_rejected(self):
  p=self.root/"packs/base/manifest.json";d=json.loads(p.read_text());d["files"][0]["destination"]="../../escape";p.write_text(json.dumps(d))
  r=self.runcli("plan",self.target,"base",ok=False);self.assertIn("Unsafe relative path",r.stderr)
if __name__=="__main__":unittest.main()
