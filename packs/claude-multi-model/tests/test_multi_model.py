#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "tools" / "multi_model.py"
CONFIG = {
    "version": 1,
    "routing": {"mode": "subscription-only", "apiBillingFallback": False},
    "providers": {
        "claude": {"enabled": True, "adapter": "native"},
        "gemini": {"enabled": True, "adapter": "gemini-cli", "command": "gemini", "model": "auto"},
        "zai-manual": {"enabled": False, "adapter": "manual-zcode-handoff"},
        "deepseek": {"enabled": False, "adapter": "unsupported-subscription"}
    },
    "worktrees": {"directory": ".claude/worktrees", "branchPrefix": "ai/"}
}


class MultiModelCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        (self.root / "README.md").write_text("fixture\n")
        subprocess.run(["git", "add", "README.md"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], cwd=self.root, check=True)
        config_dir = self.root / ".ai"
        config_dir.mkdir()
        (config_dir / "multi-model.json").write_text(json.dumps(CONFIG))
        self.state = self.root / "state"
        self.env = {**os.environ, "XDG_STATE_HOME": str(self.state)}

    def tearDown(self):
        self.temp.cleanup()

    def cli(self, *args, check=True):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.root,
            env=self.env,
            text=True,
            capture_output=True,
            check=check,
        )

    def test_worktree_create_and_clean_remove(self):
        created = self.cli("worktree", "create", "--task", "task-one")
        payload = json.loads(created.stdout)
        self.assertEqual(payload["status"], "created")
        self.assertTrue(Path(payload["worktree"]).is_dir())
        removed = self.cli("worktree", "remove", "--task", "task-one")
        self.assertEqual(json.loads(removed.stdout)["status"], "removed")

    def test_dirty_worktree_is_not_removed(self):
        created = json.loads(self.cli("worktree", "create", "--task", "dirty-task").stdout)
        (Path(created["worktree"]) / "uncommitted.txt").write_text("keep me")
        result = self.cli("worktree", "remove", "--task", "dirty-task", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(Path(created["worktree"]).is_dir())

    def test_usage_ledger_stays_outside_repository_and_excludes_prompt(self):
        self.cli("quota", "record", "--provider", "gemini", "--model", "auto",
                 "--task", "task-one", "--status", "available",
                 "--remaining", "72 percent", "--source", "manual UI observation")
        report = json.loads(self.cli("quota", "report").stdout)
        self.assertEqual(report["providers"]["gemini"]["quota_snapshots"], 1)
        self.assertFalse(str(report["ledger"]).startswith(str(self.root)))
        ledger = Path(report["ledger"]).read_text()
        self.assertNotIn("prompt", ledger.lower())
        self.assertNotIn("credential", ledger.lower())

    def test_doctor_does_not_claim_authentication(self):
        result = json.loads(self.cli("doctor").stdout)
        gemini = next(item for item in result["providers"] if item["provider"] == "gemini")
        self.assertEqual(gemini["authentication"], "unknown-not-inspected")
        self.assertEqual(gemini["subscription_entitlement"], "user-confirmation-required")


if __name__ == "__main__":
    unittest.main()
