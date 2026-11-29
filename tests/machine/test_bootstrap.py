#!/usr/bin/env python3
"""Cross-platform, side-effect-free tests for the machine bootstrap planner."""
import subprocess
import unittest
from unittest.mock import Mock
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import bootstrap


class BootstrapTests(unittest.TestCase):
    def test_existing_git_is_a_noop(self):
        plan = bootstrap.build_plan("Linux", lambda name: "/usr/bin/" + name if name in {"git", "apt-get"} else None, False)
        self.assertEqual(plan["action"], "already_satisfied")
        self.assertEqual(plan["commands"], [])
        self.assertFalse(plan["willModifyProjectFiles"])

    def test_linux_apt_plan_is_dry_run_and_requires_admin(self):
        plan = bootstrap.build_plan("Linux", lambda name: "/usr/bin/" + name if name == "apt-get" else None, False)
        self.assertEqual(plan["packageManager"], "apt-get")
        self.assertEqual(plan["commands"], [["apt-get", "install", "-y", "--no-install-recommends", "git"]])
        self.assertTrue(plan["requiresAdministrator"])
        self.assertEqual(plan["action"], "install_git")

    def test_macos_uses_homebrew(self):
        plan = bootstrap.build_plan("Darwin", lambda name: "/opt/homebrew/bin/" + name if name == "brew" else None, False)
        self.assertEqual(plan["commands"], [["brew", "install", "git"]])
        self.assertFalse(plan["requiresAdministrator"])

    def test_windows_prefers_winget_user_scope(self):
        plan = bootstrap.build_plan("Windows", lambda name: "C:/tools/" + name if name in {"winget", "scoop"} else None, False)
        self.assertEqual(plan["packageManager"], "winget")
        self.assertIn("--scope", plan["commands"][0])
        self.assertIn("user", plan["commands"][0])

    def test_missing_package_manager_requires_manual_action(self):
        plan = bootstrap.build_plan("Linux", lambda name: None, False)
        self.assertEqual(plan["action"], "manual_action_required")
        self.assertEqual(plan["commands"], [])

    def test_unsupported_platform_is_not_guessed(self):
        plan = bootstrap.build_plan("Plan9", lambda name: None, False)
        self.assertEqual(plan["action"], "manual_action_required")
        self.assertIsNone(plan["packageManager"])

    def test_apply_requires_explicit_confirmation(self):
        plan = bootstrap.build_plan("Darwin", lambda name: "/brew" if name == "brew" else None, False)
        with self.assertRaises(bootstrap.BootstrapError):
            bootstrap.apply_plan(plan, False, False, runner=Mock(), which=lambda name: "/brew")

    def test_privileged_package_manager_never_auto_elevates(self):
        plan = bootstrap.build_plan("Linux", lambda name: "/apt" if name == "apt-get" else None, False)
        runner = Mock()
        with self.assertRaisesRegex(bootstrap.BootstrapError, "elevated terminal"):
            bootstrap.apply_plan(plan, True, False, runner=runner, which=lambda name: "/apt")
        runner.assert_not_called()

    def test_apply_invokes_argument_array_without_shell_and_verifies_git(self):
        plan = bootstrap.build_plan("Darwin", lambda name: "/brew" if name == "brew" else None, False)
        runner = Mock(return_value=subprocess.CompletedProcess(["brew", "install", "git"], 0))
        calls = iter(["/brew", "/usr/bin/git"])
        result = bootstrap.apply_plan(plan, True, False, runner=runner, which=lambda name: next(calls))
        self.assertEqual(result["status"], "installed")
        self.assertEqual(runner.call_args.kwargs["shell"], False)
        self.assertEqual(runner.call_args.args[0], ["brew", "install", "git"])

    def test_apply_rejects_modified_command_plan(self):
        plan = bootstrap.build_plan("Darwin", lambda name: "/brew" if name == "brew" else None, False)
        plan["commands"] = [["python", "-c", "print('unexpected')"]]
        runner = Mock()
        with self.assertRaisesRegex(bootstrap.BootstrapError, "allowlisted"):
            bootstrap.apply_plan(plan, True, False, runner=runner, which=lambda name: "/brew")
        runner.assert_not_called()

    def test_apply_fails_when_git_does_not_appear_after_install(self):
        plan = bootstrap.build_plan("Darwin", lambda name: "/brew" if name == "brew" else None, False)
        runner = Mock(return_value=subprocess.CompletedProcess(["brew", "install", "git"], 0))
        with self.assertRaisesRegex(bootstrap.BootstrapError, "still not discoverable"):
            bootstrap.apply_plan(plan, True, False, runner=runner, which=lambda name: "/brew" if name == "brew" else None)


if __name__ == "__main__":
    unittest.main()
