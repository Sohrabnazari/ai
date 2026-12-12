#!/usr/bin/env python3
"""Tests for tools/hook_selftest.py."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import hook_selftest as selftest


class HookSelfTestTests(unittest.TestCase):
    def test_every_bundled_case_passes(self):
        out = io.StringIO()
        self.assertEqual(selftest.run_all(out), 0, out.getvalue())

    def test_registered_hooks_exist_are_executable_and_have_cases(self):
        self.assertEqual(selftest.check_registration(), [])

    def test_a_wrong_expectation_is_reported_as_a_failure(self):
        wrong = selftest.Case("block-destructive.sh", "ls must not be blocked", selftest.bash("ls"), 2)
        self.assertIsNotNone(selftest.check_case(wrong))
        wrong_text = selftest.Case("block-destructive.sh", "sudo message", selftest.bash("sudo ls"), 2, "no such text")
        self.assertIsNotNone(selftest.check_case(wrong_text))

    def test_a_missing_hook_script_is_reported(self):
        original = selftest.registered_scripts
        selftest.registered_scripts = lambda: ["does-not-exist.sh"]
        try:
            problems = selftest.check_registration()
        finally:
            selftest.registered_scripts = original
        self.assertTrue(any("missing" in problem for problem in problems))

    def test_run_one_hook_returns_exit_code_and_stderr(self):
        code, _, err = selftest.run_hook("block-destructive.sh", selftest.bash("sudo true"))
        self.assertEqual(code, 2)
        self.assertIn("Blocked destructive command", err)

    def test_block_hook_fails_open_on_unreadable_input(self):
        code, _, _ = selftest.run_hook("block-destructive.sh", "{not json")
        self.assertEqual(code, 0)

    def test_bundled_settings_quote_the_project_path(self):
        self.assertEqual(selftest.check_quoting(), [])

    def test_unquoted_project_path_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp, "providers", "x.json")
            settings.parent.mkdir()
            settings.write_text(json.dumps({"hooks": {"PreToolUse": [{"hooks": [
                {"type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/a.sh"},
                {"type": "command", "command": "\"${CLAUDE_PROJECT_DIR}/.claude/hooks/b.sh\""},
                {"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/c.py --ledger $CLAUDE_PROJECT_DIR/t.json"},
            ]}]}}))
            problems = selftest.check_quoting(Path(tmp))
        self.assertEqual(len(problems), 2, problems)
        self.assertIn("a.sh", problems[0])
        self.assertIn("t.json", problems[1])

    def test_quote_scanner_tracks_quoted_regions(self):
        quoted = ['sh -c "cd ${CLAUDE_PROJECT_DIR} && x"', 'python3 "foo ${CLAUDE_PROJECT_DIR}/x"', '"$CLAUDE_PROJECT_DIR"/x']
        unquoted = ['"a"$CLAUDE_PROJECT_DIR/x', '""${CLAUDE_PROJECT_DIR}/x', "${CLAUDE_PROJECT_DIR}/x"]
        for command in quoted:
            self.assertFalse(selftest.unquoted_project_dir(command), command)
        for command in unquoted:
            self.assertTrue(selftest.unquoted_project_dir(command), command)

    def test_only_hook_and_status_line_commands_are_checked(self):
        settings = {"mcpServers": {"x": {"command": "${CLAUDE_PROJECT_DIR}/server"}},
                    "statusLine": {"type": "command", "command": "${CLAUDE_PROJECT_DIR}/line.sh"}}
        self.assertEqual(list(selftest.hook_commands(settings)), ["${CLAUDE_PROJECT_DIR}/line.sh"])

    def test_quoted_command_runs_from_a_path_with_a_space(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp, "my project")
            hooks = project / ".claude" / "hooks"
            hooks.mkdir(parents=True)
            script = hooks / "ok.sh"
            script.write_text("#!/bin/sh\nexit 0\n")
            script.chmod(0o755)
            env = {"PATH": "/usr/bin:/bin", "CLAUDE_PROJECT_DIR": str(project)}
            quoted = subprocess.run(["bash", "-c", '"${CLAUDE_PROJECT_DIR}/.claude/hooks/ok.sh"'], env=env, capture_output=True)
            bare = subprocess.run(["bash", "-c", "${CLAUDE_PROJECT_DIR}/.claude/hooks/ok.sh"], env=env, capture_output=True)
        self.assertEqual(quoted.returncode, 0)
        self.assertNotEqual(bare.returncode, 0)


if __name__ == "__main__":
    unittest.main()
