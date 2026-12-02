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
   d=self.root/"packs"/pid
   (d/"payload.txt").write_text(pid+" content")
   (d/"settings.json").write_text(json.dumps({"model":"opus","hooks":{"Stop":[{"hooks":[{"type":"command","command":"echo 'managed'"}]}]}}))
   manifest={"id":pid,"version":"1.0.0","dependencies":{"packs":deps,"skills":["demo-skill"] if pid=="base" else []},"files":[{"source":"payload.txt","destination":".ai/vendor/packs/"+pid+"/payload.txt","strategy":"replace-if-unmodified"}]}
   if pid=="base":
    manifest["projections"]=[
     {"provider":"claude","kind":"agent","source":"payload.txt","destination":".claude/agents/base-agent.md","strategy":"create-if-missing"},
     {"provider":"claude","kind":"settings","source":"settings.json","destination":".claude/settings.json","strategy":"json-merge-if-unmodified","includeKeys":["hooks"]}
    ]
   (d/"manifest.json").write_text(json.dumps(manifest))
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

 def test_attach_dry_run_does_not_write_native_files(self):
  r=self.runcli("attach",self.target,"base","--provider","claude")
  self.assertIn(".claude/agents/base-agent.md",r.stdout)
  self.assertIn("Skills are separate",r.stdout)
  self.assertFalse((self.target/".claude").exists())

 def test_attach_projects_agent_and_hooks_only(self):
  self.runcli("attach",self.target,"base","--provider","claude","--apply")
  agent=self.target/".claude/agents/base-agent.md"
  settings=self.target/".claude/settings.json"
  self.assertEqual(agent.read_text(),"base content")
  data=json.loads(settings.read_text())
  self.assertIn("hooks",data)
  self.assertNotIn("model",data)
  lock=json.loads((self.target/".ai/lock.json").read_text())
  self.assertIn(".claude/agents/base-agent.md",lock["files"])
  self.assertIn(".claude/settings.json",lock["files"])

 def test_attach_preserves_existing_unowned_native_settings(self):
  settings=self.target/".claude/settings.json"
  settings.parent.mkdir(parents=True)
  original={"model":"opus","permissions":{"deny":["Bash(rm -rf *)"]}}
  settings.write_text(json.dumps(original))
  r=self.runcli("attach",self.target,"base","--provider","claude","--apply")
  self.assertIn("Preserved existing unowned Claude settings",r.stdout)
  self.assertEqual(json.loads(settings.read_text()),original)
  self.assertTrue((self.target/".claude/agents/base-agent.md").is_file())

 def test_attach_refuses_drifted_managed_settings_without_partial_write(self):
  self.runcli("attach",self.target,"base","--provider","claude","--apply")
  settings=self.target/".claude/settings.json"
  data=json.loads(settings.read_text());data["model"]="custom";settings.write_text(json.dumps(data))
  agent=self.target/".claude/agents/base-agent.md";agent.unlink()
  r=self.runcli("attach",self.target,"base","--provider","claude","--apply",ok=False)
  self.assertIn("Conflicts",r.stdout)
  self.assertFalse(agent.exists())
  self.assertEqual(json.loads(settings.read_text())["model"],"custom")

 def test_rollback_removes_native_projections(self):
  self.runcli("attach",self.target,"base","--provider","claude","--apply")
  self.runcli("rollback",self.target)
  self.assertFalse((self.target/".claude/agents/base-agent.md").exists())
  self.assertFalse((self.target/".claude/settings.json").exists())

 def test_attach_rejects_symlinked_claude_directory(self):
  outside=self.root/"outside";outside.mkdir()
  (self.target/".claude").symlink_to(outside,target_is_directory=True)
  r=self.runcli("attach",self.target,"base","--provider","claude",ok=False)
  self.assertIn("Refusing symlink",r.stderr)


 def test_attach_rejects_shell_commands_in_projected_hooks(self):
  settings=self.root/"packs/base/settings.json"
  data=json.loads(settings.read_text())
  data["hooks"]["Stop"][0]["hooks"][0]["command"]="echo safe; rm -rf /"
  settings.write_text(json.dumps(data))
  r=self.runcli("attach",self.target,"base","--provider","claude",ok=False)
  self.assertIn("static echo reminder",r.stderr)

if __name__=="__main__":unittest.main()
