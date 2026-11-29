#!/usr/bin/env python3
"""Tests for the cross-platform workstation bootstrap planner and safety gates."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import bootstrap


class BootstrapTests(unittest.TestCase):
    def test_linux_native_install_is_a_plan_not_an_execution(self):
        which = lambda name: "/usr/bin/" + name if name == "git" else None
        plan = bootstrap.build_plan("install", system="linux", which=which)
        self.assertEqual(plan["method"], "native")
        self.assertEqual(plan["steps"][0]["kind"], "download-and-run")
        self.assertEqual(plan["steps"][0]["url"], "https://claude.ai/install.sh")

    def test_git_install_requires_explicit_system_package_permission(self):
        which = lambda name: "/usr/bin/" + name if name == "claude" else None
        plan = bootstrap.build_plan("install", system="linux", which=which)
        self.assertTrue(any("allow-system-packages" in item for item in plan["blockers"]))
        self.assertEqual(plan["steps"], [])

    def test_linux_git_plan_uses_detected_apt_and_explicit_sudo(self):
        available = {"apt-get": "/usr/bin/apt-get", "sudo": "/usr/bin/sudo"}
        commands = bootstrap.git_install_commands("linux", which=available.get, root=False)
        self.assertEqual(commands, [
            ["sudo", "apt-get", "update"],
            ["sudo", "apt-get", "install", "-y", "git"],
        ])

    def test_linux_git_plan_avoids_sudo_when_already_root(self):
        available = {"dnf": "/usr/bin/dnf"}
        commands = bootstrap.git_install_commands("linux", which=available.get, root=True)
        self.assertEqual(commands, [["dnf", "install", "-y", "git"]])

    def test_macos_does_not_install_homebrew_implicitly(self):
        with self.assertRaises(bootstrap.BootstrapError):
            bootstrap.git_install_commands("darwin", which=lambda _: None, root=False)

    def test_homebrew_is_restricted_to_macos(self):
        with self.assertRaisesRegex(bootstrap.BootstrapError, "only on macOS"):
            bootstrap.select_method("linux", "homebrew")

    def test_malformed_non_object_state_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "bootstrap.json"
            state.write_text("[]", encoding="utf-8")
            with self.assertRaisesRegex(bootstrap.BootstrapError, "malformed"):
                bootstrap.load_state(state)

    def test_windows_native_installer_uses_official_powershell_endpoint(self):
        step = bootstrap.claude_install_step("windows", "native")
        self.assertEqual(step["kind"], "command")
        self.assertIn("https://claude.ai/install.ps1", step["command"][-1])
        self.assertNotIn("-ExecutionPolicy", step["command"])

    def test_install_is_idempotent_when_claude_already_exists(self):
        which = lambda name: "/usr/bin/" + name if name in {"git", "claude"} else None
        plan = bootstrap.build_plan("install", system="linux", which=which)
        self.assertEqual(plan["steps"], [])
        self.assertTrue(any("idempotent no-op" in note for note in plan["notes"]))

    def test_upgrade_requires_an_explicit_method_when_install_origin_is_unknown(self):
        which = lambda name: "/usr/bin/" + name if name in {"git", "claude"} else None
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(bootstrap.BootstrapError, "Installation method is unknown"):
                bootstrap.build_plan("upgrade", system="linux", which=which, state_path=Path(directory) / "missing.json")

    def test_upgrade_uses_the_recorded_native_method(self):
        which = lambda name: "/usr/bin/" + name if name in {"git", "claude"} else None
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "bootstrap.json"
            state.write_text(json.dumps({"schemaVersion": 1, "claude": {"method": "native"}}), encoding="utf-8")
            plan = bootstrap.build_plan("upgrade", system="linux", which=which, state_path=state)
        self.assertEqual(plan["steps"][0]["command"], ["/usr/bin/claude", "update"])

    def test_state_replacement_keeps_a_timestamped_backup(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "bootstrap.json"
            state.write_text('{"schemaVersion":1,"claude":{"method":"native"}}', encoding="utf-8")
            bootstrap.save_state("native", "/home/test/.local/bin/claude", "2.0.0", state)
            backups = list(Path(directory).glob("bootstrap.json.*.bak"))
            self.assertEqual(len(backups), 1)
            self.assertIn('"method": "native"', backups[0].read_text(encoding="utf-8"))
            saved = json.loads(state.read_text(encoding="utf-8"))
            self.assertEqual(saved["claude"]["version"], "2.0.0")

    def test_symlinked_state_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.json"
            target.write_text("{}", encoding="utf-8")
            link = root / "bootstrap.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(bootstrap.BootstrapError, "symlinked"):
                bootstrap.load_state(link)

    def test_blocked_plan_never_executes_anything(self):
        plan = {"blockers": ["Git missing"], "steps": []}
        with patch.object(bootstrap, "run_command") as run:
            with self.assertRaisesRegex(bootstrap.BootstrapError, "blocked"):
                bootstrap.execute_plan(plan)
            run.assert_not_called()

    def test_native_install_download_is_only_run_after_execute_plan(self):
        plan = {
            "blockers": [],
            "steps": [{"kind": "download-and-run", "url": "https://claude.ai/install.sh", "runner": "bash"}],
            "method": "native",
            "system": "linux",
        }
        with patch.object(bootstrap, "download_and_run") as download, \
             patch.object(bootstrap, "verify_claude", return_value=("/usr/bin/claude", "2.0.0")), \
             patch.object(bootstrap, "save_state", return_value=Path("/tmp/bootstrap.json")):
            result = bootstrap.execute_plan(plan)
        download.assert_called_once_with("https://claude.ai/install.sh", "bash")
        self.assertEqual(result["claude"]["version"], "2.0.0")


if __name__ == "__main__":
    unittest.main()
