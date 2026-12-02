#!/usr/bin/env python3
"""Temporary-workspace tests for the read-only workspace inventory tool."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "tools" / "workspace_inventory.py"
SPEC = importlib.util.spec_from_file_location("workspace_inventory", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class WorkspaceInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "Code" / "repo-a" / ".git").mkdir(parents=True)
        worktree = self.root / "Code" / "repo-a-worktree"
        worktree.mkdir(parents=True)
        (worktree / ".git").write_text("gitdir: ../repo-a/.git/worktrees/repo-a-worktree\n")
        (self.root / "Memory" / "Project" / "repo-a").mkdir(parents=True)
        (self.root / "Planning").mkdir()
        (self.root / "Documentation").mkdir()
        self.policy = MODULE.load_policy()

    def tearDown(self):
        self.temp.cleanup()

    def test_discovers_repositories_and_worktrees_without_reading_contents(self):
        inventory = MODULE.build_inventory(self.root, self.policy)
        repos = {item["relative_path"]: item for item in inventory["repositories"]}
        self.assertIn("Code/repo-a", repos)
        self.assertIn("Code/repo-a-worktree", repos)
        self.assertEqual(repos["Code/repo-a"]["project_brain_ref"], "Memory/Project/repo-a")
        self.assertEqual(repos["Code/repo-a-worktree"]["discovery"], "git-worktree-file")
        self.assertFalse(inventory["safety"]["file_contents_read"])
        self.assertFalse(inventory["safety"]["credentials_read"])
        self.assertFalse(inventory["safety"]["absolute_paths_emitted"])

    def test_skips_dependency_and_generated_directories(self):
        nested = self.root / "Code" / "repo-a" / "node_modules" / "nested"
        nested.mkdir(parents=True)
        (nested / ".git").mkdir()
        inventory = MODULE.build_inventory(self.root, self.policy)
        paths = {item["relative_path"] for item in inventory["repositories"]}
        self.assertNotIn("Code/repo-a/node_modules/nested", paths)

    def test_inventory_write_is_limited_to_planning_directory(self):
        payload = MODULE.build_inventory(self.root, self.policy)
        output = Path("Planning/agent-orchestration/inventory.json")
        MODULE.write_inventory(output, self.root, payload)
        self.assertTrue((self.root / output).is_file())
        with self.assertRaises(ValueError):
            MODULE.write_inventory(Path("Memory/inventory.json"), self.root, payload)

    def test_output_symlink_escape_is_refused(self):
        outside = Path(tempfile.mkdtemp())
        try:
            target = self.root / "Planning" / "agent-orchestration"
            target.mkdir(parents=True)
            link = target / "external"
            link.symlink_to(outside, target_is_directory=True)
            payload = MODULE.build_inventory(self.root, self.policy)
            with self.assertRaises(ValueError):
                MODULE.write_inventory(Path("Planning/agent-orchestration/external/report.json"), self.root, payload)
        finally:
            import shutil
            shutil.rmtree(outside)


    def test_local_overlay_customizes_roots_without_overriding_security_policy(self):
        extra_repo = self.root / "ExtraCode" / "repo-b" / ".git"
        extra_repo.mkdir(parents=True)
        config = self.root / "Planning" / "agent-orchestration" / "workspace-policy.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(json.dumps({
            "workspace": {
                "code_roots": ["Code", "ExtraCode"],
                "knowledge_roots": ["Brain", "Planning"],
            }
        }), encoding="utf-8")

        policy = MODULE.load_policy(config.relative_to(self.root), self.root)
        inventory = MODULE.build_inventory(self.root, policy)
        paths = {item["relative_path"] for item in inventory["repositories"]}
        self.assertIn("Code/repo-a", paths)
        self.assertIn("ExtraCode/repo-b", paths)
        self.assertEqual(policy["knowledge"]["default_access"], "read_only")
        self.assertTrue(policy["knowledge"]["indexing"]["allowlist_only"])

    def test_local_overlay_rejects_unsafe_roots_and_policy_overrides(self):
        config = self.root / "Planning" / "workspace-policy.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        invalid_overlays = [
            {"workspace": {"code_roots": ["/etc"]}},
            {"workspace": {"knowledge_roots": ["../outside"]}},
            {"workspace": {"code_roots": ["Code"], "auto_deploy": True}},
            {"workspace": {"code_roots": ["Code", "Code"]}},
        ]
        for overlay in invalid_overlays:
            with self.subTest(overlay=overlay):
                config.write_text(json.dumps(overlay), encoding="utf-8")
                with self.assertRaises(ValueError):
                    MODULE.load_policy(config.relative_to(self.root), self.root)

    def test_local_overlay_refuses_config_symlink_escape(self):
        outside = Path(tempfile.mkdtemp())
        try:
            target = outside / "workspace-policy.json"
            target.write_text(json.dumps({"workspace": {"code_roots": ["Code"]}}), encoding="utf-8")
            link = self.root / "Planning" / "external-policy.json"
            link.symlink_to(target)
            with self.assertRaises(ValueError):
                MODULE.load_policy(link, self.root)
        finally:
            import shutil
            shutil.rmtree(outside)

    def test_external_symlink_root_is_blocked(self):
        outside = Path(tempfile.mkdtemp())
        try:
            link = self.root / "Brain"
            link.symlink_to(outside, target_is_directory=True)
            roots = MODULE.discover_roots(self.root, ["Brain"])
            self.assertEqual(roots[0]["status"], "blocked_external_symlink")
        finally:
            import shutil
            shutil.rmtree(outside)


if __name__ == "__main__":
    unittest.main()
