#!/usr/bin/env python3
"""Tests for tools/hook_selftest.py."""
import io
import sys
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


if __name__ == "__main__":
    unittest.main()
