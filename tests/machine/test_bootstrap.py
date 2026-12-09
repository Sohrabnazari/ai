
#!/usr/bin/env python3
"""Cross-platform bootstrap planning and safety regression tests."""
import sys
import unittest
from unittest.mock import Mock, patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import bootstrap


def facts(os_name, **overrides):
    value = {
        "os": os_name, "distribution": "ubuntu" if os_name == "linux" else "",
        "architecture": "x86_64", "python": "3.12.0", "python_ok": True,
        "git": "/usr/bin/git", "curl": "/usr/bin/curl", "claude": None,
        "package_managers": {k: None for k in ("apt-get","dnf","apk","pacman","zypper","brew","winget","sudo")},
    }
    value.update(overrides)
    return value


class BootstrapTests(unittest.TestCase):
    def test_linux_apt_plan_is_explicit_and_does_not_auto_run_claude_script(self):
        f = facts("linux", git=None, curl=None)
        f["package_managers"].update({"apt-get": "/usr/bin/apt-get", "sudo": "/usr/bin/sudo"})
        # Plan as a regular user; the result must not depend on who runs the tests.
        with patch.object(bootstrap.os, "geteuid", return_value=1000, create=True):
            plan = bootstrap.build_plan(f)
        self.assertEqual(plan["actions"], [])
        self.assertTrue(any("sudo apt-get install -y git curl" in x for x in plan["manual_steps"]))
        self.assertTrue(any("claude.ai/install.sh" in x for x in plan["manual_steps"]))
        self.assertFalse(plan["safety"]["remote_scripts_executed"])

    def test_macos_brew_plan_includes_claude_cask_only_when_missing(self):
        f = facts("darwin", git=None)
        f["package_managers"]["brew"] = "/opt/homebrew/bin/brew"
        plan = bootstrap.build_plan(f)
        self.assertEqual([x["id"] for x in plan["actions"]], ["git","claude-code"])
        self.assertEqual(plan["actions"][-1]["argv"], ["brew","install","--cask","claude-code"])

    def test_windows_winget_plan_is_pinned_to_official_package_ids(self):
        f = facts("windows", git=None)
        f["package_managers"]["winget"] = "C:\\Windows\\System32\\winget.exe"
        plan = bootstrap.build_plan(f)
        self.assertEqual([x["id"] for x in plan["actions"]], ["git","claude-code"])
        self.assertIn("Anthropic.ClaudeCode", plan["actions"][-1]["argv"])

    def test_linux_without_package_manager_is_manual_only(self):
        plan = bootstrap.build_plan(facts("linux", git=None))
        self.assertEqual(plan["actions"], [])
        self.assertTrue(plan["manual_steps"])

    def test_plan_does_not_execute_commands(self):
        with patch("bootstrap.subprocess.run") as runner:
            plan = bootstrap.build_plan(facts("darwin", git=None, package_managers={"brew":"/brew"}))
            self.assertTrue(plan["actions"])
            runner.assert_not_called()

    def test_apply_uses_argv_and_never_shell(self):
        runner = Mock(return_value=Mock(returncode=0))
        plan = {"actions":[{"id":"git","argv":["brew","install","git"]}]}
        result = bootstrap.apply_plan(plan, runner=runner)
        self.assertTrue(result["applied"])
        runner.assert_called_once_with(["brew","install","git"], shell=False, check=False, timeout=1800)

    def test_apply_stops_after_first_failed_command(self):
        runner = Mock(return_value=Mock(returncode=1))
        plan = {"actions":[{"id":"git","argv":["brew","install","git"]},{"id":"claude-code","argv":["brew","install","--cask","claude-code"]}]}
        result = bootstrap.apply_plan(plan, runner=runner)
        self.assertFalse(result["applied"])
        self.assertEqual(len(result["results"]), 1)

    def test_apply_requires_explicit_confirmation(self):
        with patch("bootstrap.detect", return_value=facts("darwin", git=None, package_managers={"brew": "/brew"})), \
                patch("bootstrap.subprocess.run") as runner:
            self.assertEqual(bootstrap.main(["apply"]), 2)
            runner.assert_not_called()

    def test_apply_fails_when_git_does_not_appear_after_install(self):
        missing = facts("darwin", git=None, package_managers={"brew": "/brew"})
        with patch("bootstrap.detect", return_value=missing), \
                patch("bootstrap.apply_plan", return_value={"applied": True, "results": []}), \
                patch("bootstrap.shutil.which", return_value=None):
            self.assertEqual(bootstrap.main(["apply", "--yes"]), 1)

    def test_upgrade_guide_is_read_only_and_offers_install_method_commands(self):
        mac = facts("darwin", claude="/Users/test/.local/bin/claude")
        mac["package_managers"]["brew"] = "/opt/homebrew/bin/brew"
        guide = bootstrap.upgrade_guide(mac)
        self.assertIn(["brew", "upgrade", "--cask", "claude-code"], [x["argv"] for x in guide["options"]])
        self.assertIn(["claude", "update"], [x["argv"] for x in guide["options"]])
        self.assertFalse(guide.get("executed", False))

    def test_api_credentials_and_auth_are_never_in_plan(self):
        plan = bootstrap.build_plan(facts("linux"))
        self.assertFalse(plan["safety"]["credentials_read_or_transferred"])
        self.assertFalse(plan["safety"]["claude_authentication_inspected"])
        self.assertFalse(plan["safety"]["api_key_fallback_configured"])
        self.assertNotIn("ANTHROPIC_API_KEY", str(plan))


if __name__ == "__main__":
    unittest.main()
