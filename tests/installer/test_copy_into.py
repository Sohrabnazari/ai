#!/usr/bin/env python3
"""Tests for the Claude Code setup that installer/copy-into.sh writes into a new project."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FRAGMENT = ROOT / "providers" / "claude" / "settings" / "hooks.fragment.json"
LOCAL_ENTRIES = [".claude/settings.local.json", "CLAUDE.local.md", ".claude/worktrees/"]
BLOCK_FORCE_PUSH = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push --force origin main"}})


def install(target: Path, *mode: str) -> None:
    subprocess.run([str(ROOT / "copy-into.sh"), str(target), *mode], check=True, capture_output=True, text=True)


def git_init(path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(path)], check=True)


def commands(settings: Path) -> list[str]:
    data = json.loads(settings.read_text())
    return [hook["command"] for entries in data["hooks"].values() for entry in entries for hook in entry["hooks"]]


class CopyIntoClaudeSetupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_hooks_run_from_a_project_path_with_a_space(self):
        target = self.tmp / "my project"
        target.mkdir()
        git_init(target)
        install(target)
        hooks = commands(target / ".claude" / "settings.json")
        self.assertTrue(hooks)
        guard = next(command for command in hooks if "block-destructive" in command)
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(target))
        result = subprocess.run(["bash", "-c", guard], input=BLOCK_FORCE_PUSH, text=True, capture_output=True, cwd="/", env=env)
        self.assertEqual(result.returncode, 2, result.stderr)

    def test_reinstall_replaces_an_older_unquoted_entry_without_duplicates(self):
        target = self.tmp / "old"
        target.mkdir()
        git_init(target)
        old = json.loads(FRAGMENT.read_text().replace('\\"', ""))
        (target / ".claude").mkdir()
        (target / ".claude" / "settings.json").write_text(json.dumps(old))
        install(target)
        install(target)
        hooks = commands(target / ".claude" / "settings.json")
        self.assertEqual(sorted(hooks), sorted(commands(FRAGMENT)))

    def test_entry_that_differs_by_other_quoting_is_kept(self):
        target = self.tmp / "custom"
        target.mkdir()
        git_init(target)
        custom = {"matcher": "Bash", "hooks": [{"type": "command", "command": 'grep -q "a b" notes.txt'}]}
        lookalike = {"matcher": "Bash", "hooks": [{"type": "command", "command": "grep -q a b notes.txt"}]}
        (target / ".claude").mkdir()
        (target / ".claude" / "settings.json").write_text(json.dumps({"hooks": {"PreToolUse": [custom, lookalike]}}))
        install(target)
        pre = json.loads((target / ".claude" / "settings.json").read_text())["hooks"]["PreToolUse"]
        self.assertIn(custom, pre)
        self.assertIn(lookalike, pre)

    def test_gitignore_gains_local_entries_once(self):
        target = self.tmp / "ignore"
        target.mkdir()
        git_init(target)
        (target / ".gitignore").write_text("node_modules")
        install(target)
        install(target, "review-loop")
        lines = (target / ".gitignore").read_text().splitlines()
        self.assertEqual(lines, ["node_modules", *LOCAL_ENTRIES])

    def test_gitignore_is_created_in_a_git_checkout_only(self):
        in_git = self.tmp / "in-git"
        in_git.mkdir()
        git_init(in_git)
        install(in_git)
        self.assertEqual((in_git / ".gitignore").read_text().splitlines(), LOCAL_ENTRIES)
        no_git = self.tmp / "no-git"
        no_git.mkdir()
        install(no_git)
        self.assertFalse((no_git / ".gitignore").exists())


if __name__ == "__main__":
    unittest.main()
