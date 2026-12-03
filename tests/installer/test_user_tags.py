#!/usr/bin/env python3
"""User-owned action tags: validation, overlay on the built-in catalog, add/remove, external skills."""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import tagstore  # noqa: E402

SCRIPT = ROOT / "installer" / "manage.py"


def run(tags_file, *args, ok=True, env_extra=None):
    env = dict(os.environ, AI_KIT_TAGS_FILE=str(tags_file), **(env_extra or {}))
    r = subprocess.run(["python3", str(SCRIPT), "--tags-file", str(tags_file), *map(str, args)], text=True, capture_output=True, env=env)
    if ok and r.returncode:
        raise AssertionError(r.stdout + r.stderr)
    if not ok and not r.returncode:
        raise AssertionError("expected failure: " + r.stdout)
    return r


class StoreTests(unittest.TestCase):
    def test_validate_rejects_bad_input(self):
        for bad in ({"id": "Bad Id"}, {"id": "ok", "packs": "frontend"}, {"id": "ok", "packs": ["../x"]},
                    {"id": "ok", "external": [{"source": "not-a-source", "skill": "x"}]},
                    {"id": "ok", "provides": {"servers": ["x"]}}, "tag", {"id": "x" * 41}):
            with self.assertRaises(tagstore.TagError):
                tagstore.validate(bad)

    def test_validate_normalises_and_dedupes(self):
        tag = tagstore.validate({"id": "a1", "packs": ["frontend", "frontend"], "skills": [" s "]})
        self.assertEqual((tag["packs"], tag["skills"], tag["status"], tag["domain"]), (["frontend"], ["s"], "custom", "custom"))

    def test_add_replace_merge_remove(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sub" / "tags.json"
            tagstore.add(path, {"id": "t", "skills": ["a"]})
            tagstore.add(path, {"id": "t", "skills": ["b"]})
            self.assertEqual(tagstore.load(path)[0]["skills"], ["b"])
            tagstore.add(path, {"id": "t", "skills": ["c"], "provides": {"bots": ["x"]}}, merge=True)
            tagstore.add(path, {"id": "t", "provides": {"bots": ["y"]}}, merge=True)
            tag = tagstore.load(path)[0]
            self.assertEqual((tag["skills"], tag["provides"]["bots"]), (["b", "c"], ["x", "y"]))
            self.assertTrue(tagstore.remove(path, "t"))
            self.assertFalse(tagstore.remove(path, "t"))
            self.assertEqual(tagstore.load(path), [])

    def test_broken_file_is_an_error_not_a_crash(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "tags.json"
            path.write_text("{nope")
            with self.assertRaises(tagstore.TagError):
                tagstore.load(path)
            path.write_text('{"tags": "x"}')
            with self.assertRaises(tagstore.TagError):
                tagstore.load(path)


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.tags = self.dir / "tags.json"
        self.project = self.dir / "project"
        self.project.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_list_show_and_install_by_user_tag(self):
        run(self.tags, "tags", "add", "my-frontend", "--name", "My frontend", "--pack", "frontend", "--skill", "react-frontend-engineering",
            "--external", "owner/repo:some-skill", "--gap", "no design system")
        listing = run(self.tags, "tags").stdout
        self.assertIn("my-frontend", listing)
        self.assertIn("user", listing)
        self.assertIn("web-frontend", listing)  # built-in tags still listed
        self.assertEqual(json.loads(run(self.tags, "tags", "show", "my-frontend").stdout)["external"][0]["skill"], "some-skill")
        out = run(self.tags, "plan", self.project, "@my-frontend").stdout
        self.assertIn("frontend", out)
        self.assertIn("npx skills add owner/repo --skill some-skill", out)
        self.assertIn("Recommended skills", out)
        self.assertFalse(any(self.project.iterdir()), "a plan writes nothing")

    def test_unknown_pack_in_a_user_tag_blocks_install_with_a_helpful_error(self):
        run(self.tags, "tags", "add", "ghost", "--pack", "no-such-pack")
        r = run(self.tags, "plan", self.project, "@ghost", ok=False)
        self.assertIn("no-such-pack", r.stdout + r.stderr)
        self.assertIn("capability_builder", r.stdout + r.stderr)

    def test_tag_with_only_external_skills_is_installable(self):
        run(self.tags, "tags", "add", "only-ext", "--external", "owner/repo:skill-a")
        out = run(self.tags, "plan", self.project, "@only-ext").stdout
        self.assertIn("npx skills add owner/repo --skill skill-a", out)

    def test_user_tag_overrides_built_in_with_a_notice_and_builtins_cannot_be_removed(self):
        r = run(self.tags, "tags", "add", "web-frontend", "--pack", "frontend")
        self.assertEqual(r.returncode, 0)
        self.assertIn("overrides the built-in", run(self.tags, "tags").stdout)
        run(self.tags, "tags", "remove", "web-frontend")
        r = run(self.tags, "tags", "remove", "web-frontend", ok=False)
        self.assertIn("built-in tags cannot be removed", r.stdout + r.stderr)

    def test_builtin_catalog_file_is_never_written(self):
        before = (ROOT / "registry/action-tags.json").read_bytes()
        run(self.tags, "tags", "add", "x1", "--pack", "frontend")
        run(self.tags, "tags", "remove", "x1")
        self.assertEqual((ROOT / "registry/action-tags.json").read_bytes(), before)

    def test_bad_ids_and_missing_id_are_refused(self):
        run(self.tags, "tags", "add", "Bad Id", ok=False)
        run(self.tags, "tags", "add", ok=False)
        self.assertFalse(self.tags.exists())


class NamespaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.tags = self.dir / "tags.json"
        self.project = self.dir / "project"
        (self.project / ".ai").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_dotted_ids_validate(self):
        for good in ("sohrab.creator.explainer-video", "team.marketing.campaign-launch", "project-x.customer-demo.prepare", "web-frontend", "a.b.c.d.e"):
            self.assertEqual(tagstore.validate({"id": good})["id"], good)
        for bad in ("a..b", ".a", "a.", "Sohrab.x", "a.b.c.d.e.f", "a b.c", "a/b", "-a.b", "a." + "x" * 41, "x." * 49 + "x"):
            with self.assertRaises(tagstore.TagError):
                tagstore.validate({"id": bad})

    def test_metadata_is_validated_and_defaulted(self):
        tag = tagstore.validate({"id": "a1", "description": "  multi \n line ", "aliases": ["make a bot"], "version": "2.1.0"})
        self.assertEqual((tag["description"], tag["aliases"], tag["version"]), ("multi line", ["make a bot"], "2.1.0"))
        self.assertEqual(tagstore.validate({"id": "a1"})["version"], "1.0.0")
        with self.assertRaises(tagstore.TagError):
            tagstore.validate({"id": "a1", "version": "latest"})
        with self.assertRaises(tagstore.TagError):
            tagstore.validate({"id": "a1", "requires": ["Bad Id"]})
        with self.assertRaises(tagstore.TagError):
            tagstore.validate({"id": "a1", "provenance": {"k": 5}})

    def test_install_by_namespaced_tag_and_gate_notice(self):
        run(self.tags, "tags", "add", "sohrab.creator.explainer-video", "--pack", "frontend", "--gate", "publishing", "--gate", "asset rights")
        out = run(self.tags, "plan", self.project, "@sohrab.creator.explainer-video").stdout
        self.assertIn("needs a human to approve: publishing, asset rights", out)
        self.assertIn("frontend", out)

    def test_find_resolves_plain_words_through_aliases_and_descriptions(self):
        run(self.tags, "tags", "add", "sohrab.creator.explainer-video", "--alias", "make a grok bot for explainer reels",
            "--description", "Makes short explainer videos end to end")
        out = run(self.tags, "tags", "find", "grok", "bot", "explainer", "reels").stdout
        self.assertEqual(out.splitlines()[0].split()[0], "sohrab.creator.explainer-video")
        self.assertIn("No tag matches", run(self.tags, "tags", "find", "zzzz", "qqqq").stdout)
        self.assertNotEqual(run(self.tags, "tags", "find", ok=False).returncode, 0)

    def test_project_scope_overrides_user_and_user_overrides_org(self):
        org = self.dir / "org.json"
        org.write_text(json.dumps({"tags": [{"id": "team.x.y", "skills": ["org-skill"]}]}))
        run(self.tags, "tags", "add", "team.x.y", "--skill", "user-skill")
        env = {"AI_KIT_ORG_TAGS_FILE": str(org)}
        out = run(self.tags, "tags", "show", "team.x.y", env_extra=env)
        self.assertIn("overrides the org", out.stdout)
        self.assertEqual(json.loads(out.stdout.split("\n", 1)[1])["source"], "user")
        (self.project / ".ai" / "action-tags.json").write_text(json.dumps({"tags": [{"id": "team.x.y", "skills": ["project-skill"]}]}))
        plan = run(self.tags, "plan", self.project, "@team.x.y", env_extra=env)
        self.assertIn("project-skill", plan.stdout)
        self.assertNotIn("user-skill", plan.stdout.split("Recommended skills")[-1])
        self.assertIn("the project tag @team.x.y overrides the user one", plan.stdout)

    def test_project_scope_add_writes_only_that_file(self):
        run(self.tags, "tags", "add", "proj.a.b", "--scope", "project", "--project", self.project, "--skill", "s1")
        self.assertTrue((self.project / ".ai" / "action-tags.json").is_file())
        self.assertFalse(self.tags.exists())
        self.assertIn("proj.a.b", run(self.tags, "tags", "--project", self.project).stdout)
        run(self.tags, "tags", "add", "x.y.z", "--scope", "project", ok=False)

    def test_requires_expand_first_and_dedupe(self):
        run(self.tags, "tags", "add", "base.setup.install", "--pack", "frontend")
        run(self.tags, "tags", "add", "app.feature.build", "--pack", "review-loop", "--requires", "base.setup.install", "--skill", "s2")
        out = run(self.tags, "plan", self.project, "@app.feature.build", "@base.setup.install").stdout
        self.assertEqual(out.count("Resolved packs:"), 1)
        resolved = [l for l in out.splitlines() if l.startswith("Resolved packs")][0]
        self.assertLess(resolved.index("frontend"), resolved.index("review-loop"))

    def test_requires_cycle_and_unknown_requirement_are_errors(self):
        run(self.tags, "tags", "add", "cyc.a.x", "--skill", "s", "--requires", "cyc.b.x")
        run(self.tags, "tags", "add", "cyc.b.x", "--skill", "s", "--requires", "cyc.a.x")
        r = run(self.tags, "plan", self.project, "@cyc.a.x", ok=False)
        self.assertIn("cycle", r.stdout + r.stderr)
        run(self.tags, "tags", "add", "lonely.a.x", "--skill", "s", "--requires", "does.not.exist")
        r = run(self.tags, "plan", self.project, "@lonely.a.x", ok=False)
        self.assertIn("Unknown action tag", r.stdout + r.stderr)

    def test_restore_undoes_one_change_and_toggles(self):
        run(self.tags, "tags", "add", "keep.me.now", "--skill", "s1")
        run(self.tags, "tags", "add", "second.tag.x", "--skill", "s1")
        self.assertIn("second.tag.x", run(self.tags, "tags").stdout)
        run(self.tags, "tags", "restore")
        self.assertNotIn("second.tag.x", run(self.tags, "tags").stdout)
        run(self.tags, "tags", "restore")
        self.assertIn("second.tag.x", run(self.tags, "tags").stdout)
        fresh = self.dir / "fresh.json"
        run(fresh, "tags", "restore", ok=False)


if __name__ == "__main__":
    unittest.main()
