#!/usr/bin/env python3
"""Regression tests for safe project attachment and native-config preservation."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import attach


class AttachmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.target = Path(self.temp.name) / "project"
        self.target.mkdir()
        self.profile = ROOT / "profiles" / "claude-max.json"

    def tearDown(self):
        self.temp.cleanup()

    def plan(self, packs=None, skills=None):
        return attach.build_plan(self.target, packs or [], skills or [], self.profile)

    def test_plan_is_read_only_and_includes_skill_dependencies(self):
        plan = self.plan(packs=["frontend"])
        self.assertIn("frontend-workflow", plan["skills"])
        self.assertTrue(any(x["path"] == "AGENTS.md" for x in plan["projectFiles"]))
        self.assertFalse((self.target / "AGENTS.md").exists())
        self.assertTrue(plan["safety"]["dryRunByDefault"])

    def test_apply_copies_skill_and_creates_claude_bridge(self):
        plan = self.plan(packs=["frontend"])
        result = attach.apply_plan(plan, self.target)
        self.assertTrue(result["applied"])
        self.assertTrue((self.target / "AGENTS.md").is_file())
        self.assertEqual((self.target / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        self.assertTrue((self.target / ".claude/skills/frontend-workflow/SKILL.md").is_file())
        projection = json.loads((self.target / ".ai/project-profile.json").read_text())
        self.assertEqual(projection["profileId"], "claude-max-portable")
        self.assertNotIn("mode", projection.get("authentication", ""))
        self.assertEqual(projection["authentication"], "local-interactive-not-projected")

    def test_existing_native_config_is_never_overwritten(self):
        (self.target / "CLAUDE.md").write_text("# Project instructions\n")
        (self.target / "AGENTS.md").write_text("# Custom project instructions\n")
        (self.target / ".claude").mkdir()
        (self.target / ".claude/settings.json").write_text('{"model":"custom"}\n')
        (self.target / ".mcp.json").write_text('{"mcpServers":{}}\n')
        plan = self.plan(skills=["review-loop"])
        result = attach.apply_plan(plan, self.target)
        self.assertTrue(result["applied"])
        self.assertEqual((self.target / "CLAUDE.md").read_text(), "# Project instructions\n")
        self.assertEqual((self.target / "AGENTS.md").read_text(), "# Custom project instructions\n")
        self.assertEqual((self.target / ".claude/settings.json").read_text(), '{"model":"custom"}\n')
        self.assertEqual((self.target / ".mcp.json").read_text(), '{"mcpServers":{}}\n')
        self.assertIn(".claude/settings.json", plan["preservedNativeConfig"])

    def test_unowned_skill_file_is_a_conflict(self):
        destination = self.target / ".claude/skills/review-loop/SKILL.md"
        destination.parent.mkdir(parents=True)
        destination.write_text("user-owned")
        plan = self.plan(skills=["review-loop"])
        self.assertIn(".claude/skills/review-loop/SKILL.md", plan["conflicts"])
        with self.assertRaises(attach.AttachmentError):
            attach.apply_plan(plan, self.target)
        self.assertEqual(destination.read_text(), "user-owned")

    def test_symlinked_skill_destination_is_rejected(self):
        outside = Path(self.temp.name) / "outside"
        outside.mkdir()
        claude = self.target / ".claude"
        claude.mkdir()
        (claude / "skills").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(attach.AttachmentError, "symlink"):
            self.plan(skills=["frontend-workflow"])

    def test_unknown_skill_is_rejected(self):
        with self.assertRaisesRegex(attach.AttachmentError, "Unknown skill"):
            self.plan(skills=["not-a-real-skill"])

    def test_rollback_removes_newly_attached_files(self):
        plan = self.plan(skills=["review-loop"])
        attach.apply_plan(plan, self.target)
        result = attach.rollback(self.target)
        self.assertTrue(result["rolledBack"])
        self.assertFalse((self.target / "AGENTS.md").exists())
        self.assertFalse((self.target / "CLAUDE.md").exists())
        self.assertFalse((self.target / ".claude/skills/review-loop/SKILL.md").exists())
        self.assertFalse((self.target / ".ai/attachment-lock.json").exists())

    def test_rollback_refuses_project_drift_before_any_restore(self):
        plan = self.plan(skills=["review-loop"])
        attach.apply_plan(plan, self.target)
        (self.target / "CLAUDE.md").write_text("user changed this\n")
        agents = (self.target / "AGENTS.md").read_text()
        with self.assertRaisesRegex(attach.AttachmentError, "project file changed"):
            attach.rollback(self.target)
        self.assertEqual((self.target / "AGENTS.md").read_text(), agents)

    def test_existing_profile_projection_conflict_is_not_overwritten(self):
        path = self.target / ".ai/project-profile.json"
        path.parent.mkdir()
        path.write_text('{"owner":"project"}\n')
        plan = self.plan()
        self.assertIn(".ai/project-profile.json", plan["conflicts"])

    def test_profile_projection_schema_excludes_transferable_authentication(self):
        plan = self.plan()
        projection = json.loads(next(x["content"] for x in plan["_operations"] if x["path"] == ".ai/project-profile.json"))
        schema = json.loads((ROOT / "schemas/project-attachment.schema.json").read_text())
        self.assertEqual(projection["authentication"], "local-interactive-not-projected")
        self.assertNotIn("token", json.dumps(projection).lower())
        self.assertEqual(schema["properties"]["authentication"]["const"], "local-interactive-not-projected")


if __name__ == "__main__":
    unittest.main()
