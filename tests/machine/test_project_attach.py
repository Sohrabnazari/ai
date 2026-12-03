#!/usr/bin/env python3
"""Offline regression tests for project-local Claude pack attachment."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import project_attach as attach


class ProjectAttachmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.target = Path(self.temp.name) / "project"
        self.target.mkdir()
        (self.target / ".ai/vendor/packs/frontend").mkdir(parents=True)
        (self.target / ".ai/vendor/packs/review-loop").mkdir(parents=True)
        lock = {
            "schemaVersion": 1,
            "repository": "Sohrabnazari/ai",
            "packs": {"frontend": {"version": "0.3.0"}, "review-loop": {"version": "0.3.0"}},
            "files": {},
        }
        (self.target / ".ai/lock.json").write_text(json.dumps(lock), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_plan_is_read_only_and_resolves_pack_dependencies(self):
        plan = attach.build_plan(self.target, ["review-loop"])
        self.assertEqual(list(plan["packs"]), ["frontend", "review-loop"])
        self.assertFalse((self.target / ".claude").exists())
        self.assertGreater(len(plan["operations"]), 0)

    def test_apply_projects_skills_agents_rules_and_merges_settings(self):
        settings = self.target / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text(json.dumps({
            "permissions": {"allow": ["Bash(git status)"]},
            "env": {"PROJECT_FLAG": "preserve"},
        }), encoding="utf-8")
        plan = attach.build_plan(self.target, ["frontend"])
        result = attach.apply_plan(plan)
        self.assertEqual(result["status"], "applied")
        self.assertTrue((self.target / ".claude/skills/frontend-workflow/SKILL.md").is_file())
        self.assertTrue((self.target / ".claude/agents/ticket-worker.md").is_file())
        self.assertTrue((self.target / ".claude/rules/ai-dev-kit-frontend.md").is_file())
        merged = json.loads(settings.read_text(encoding="utf-8"))
        self.assertEqual(merged["env"]["PROJECT_FLAG"], "preserve")
        self.assertIn("Bash(git status)", merged["permissions"]["allow"])
        self.assertIn("enabledPlugins", merged)
        self.assertTrue((self.target / ".ai/project-attachments.json").is_file())
        self.assertTrue((self.target / result["backup"] / "backup.json").is_file())

    def test_second_apply_is_idempotent(self):
        first = attach.build_plan(self.target, ["frontend"])
        attach.apply_plan(first)
        second = attach.build_plan(self.target, ["frontend"])
        self.assertFalse(second["conflicts"])
        self.assertTrue(all(op["action"] == "unchanged" for op in second["operations"]))
        self.assertIsNone(second["settings"])
        self.assertEqual(attach.apply_plan(second)["status"], "unchanged")

    def test_existing_project_setting_conflict_is_not_overwritten(self):
        settings = self.target / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text(json.dumps({"model": "sonnet"}), encoding="utf-8")
        with self.assertRaises(attach.AttachError):
            attach.build_plan(self.target, ["review-loop"])
        self.assertEqual(json.loads(settings.read_text())["model"], "sonnet")
        self.assertFalse((self.target / ".claude/skills").exists())

    def test_unowned_existing_file_conflict_is_not_overwritten(self):
        destination = self.target / ".claude/skills/frontend-workflow/SKILL.md"
        destination.parent.mkdir(parents=True)
        destination.write_text("project-owned skill", encoding="utf-8")
        plan = attach.build_plan(self.target, ["frontend"])
        self.assertIn(".claude/skills/frontend-workflow/SKILL.md", plan["conflicts"])
        with self.assertRaises(attach.AttachError):
            attach.apply_plan(plan)
        self.assertEqual(destination.read_text(), "project-owned skill")

    def test_modified_managed_file_is_reported_as_drift_and_blocks_update(self):
        attach.apply_plan(attach.build_plan(self.target, ["frontend"]))
        destination = self.target / ".claude/agents/ticket-worker.md"
        destination.write_text(destination.read_text() + "\nlocal edit\n", encoding="utf-8")
        plan = attach.build_plan(self.target, ["frontend"])
        self.assertIn(".claude/agents/ticket-worker.md", plan["conflicts"])
        status = attach.status(self.target)
        self.assertGreater(status["driftCount"], 0)

    def test_modified_settings_are_not_silently_merged(self):
        attach.apply_plan(attach.build_plan(self.target, ["frontend"]))
        settings = self.target / ".claude/settings.json"
        value = json.loads(settings.read_text())
        value["customProjectSetting"] = True
        settings.write_text(json.dumps(value), encoding="utf-8")
        plan = attach.build_plan(self.target, ["frontend"])
        self.assertIn(".claude/settings.json", plan["conflicts"])
        with self.assertRaises(attach.AttachError):
            attach.apply_plan(plan)

    def test_pack_must_be_staged_by_existing_safe_installer(self):
        (self.target / ".ai/lock.json").write_text(json.dumps({
            "schemaVersion": 1, "packs": {}, "files": {}
        }), encoding="utf-8")
        with self.assertRaises(attach.AttachError):
            attach.build_plan(self.target, ["frontend"])

    def test_symlinked_destination_is_rejected(self):
        (self.target / ".claude").mkdir()
        external = Path(self.temp.name) / "external"
        external.mkdir()
        (self.target / ".claude/agents").symlink_to(external, target_is_directory=True)
        with self.assertRaises(attach.AttachError):
            attach.build_plan(self.target, ["frontend"])

    def test_no_settings_mode_does_not_create_native_settings(self):
        plan = attach.build_plan(self.target, ["frontend"], include_settings=False)
        attach.apply_plan(plan)
        self.assertFalse((self.target / ".claude/settings.json").exists())
        self.assertTrue((self.target / ".claude/skills/frontend-workflow/SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
