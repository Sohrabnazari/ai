#!/usr/bin/env python3
"""Regression tests for the secret-safe H0 inventory collector."""
import importlib.util, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("h0_inventory", ROOT / "tools" / "h0_inventory.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)

class H0InventoryTests(unittest.TestCase):
    def test_child_environment_excludes_secrets_and_proxies(self):
        with patch.dict(os.environ, {"PATH": "/usr/bin", "HOME": "/home/private", "ANTHROPIC_API_KEY": "secret", "HTTPS_PROXY": "https://secret", "LANG": "C.UTF-8"}, clear=True):
            self.assertEqual(MODULE.minimal_env(), {"PATH": "/usr/bin", "LANG": "C.UTF-8"})

    def test_version_redaction_removes_token_url_and_user_path(self):
        value = "CLI 1.2 token=abc https://example.invalid /home/alice/.config"
        result = MODULE.redact(value)
        self.assertNotIn("abc", result)
        self.assertNotIn("https://example.invalid", result)
        self.assertNotIn("/home/alice", result)

    def test_missing_provider_is_not_executed(self):
        with patch.object(MODULE.shutil, "which", return_value=None), patch.object(MODULE, "run_probe") as probe:
            result = MODULE.provider_inventory()
        probe.assert_not_called()
        self.assertEqual(result["claude"], {"available": False, "version": None, "status": "not_installed"})

    def test_cursor_uses_unambiguous_command(self):
        def found(name):
            return "/usr/bin/cursor-agent" if name == "cursor-agent" else None
        with patch.object(MODULE.shutil, "which", side_effect=found), patch.object(MODULE, "run_probe", return_value=(0, "Cursor 1.0")) as probe:
            result = MODULE.provider_inventory()
        self.assertEqual(probe.call_args.args[0], ["cursor-agent", "--version"])
        self.assertEqual(result["cursor"]["status"], "version_detected")

    def test_output_is_exclusive_and_owner_only(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.json"
            MODULE.write_exclusive(path, "{}")
            self.assertEqual(path.read_text(), "{}\n")
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                MODULE.write_exclusive(path, '{"overwrite":true}')
            self.assertEqual(path.read_text(), "{}\n")

    def test_fixture_has_explicit_non_execution_boundary(self):
        fixture = json.loads((ROOT / "tests/platform/fixtures/h0-inventory.example.json").read_text())
        schema = json.loads((ROOT / "schemas/h0-inventory.schema.json").read_text())
        self.assertEqual(fixture["schema_version"], schema["properties"]["schema_version"]["const"])
        self.assertTrue(fixture["collection_boundary"]["read_only"])
        self.assertFalse(fixture["collection_boundary"]["credentials_read"])
        self.assertFalse(fixture["collection_boundary"]["provider_tasks_executed"])
        self.assertFalse(fixture["collection_boundary"]["worker_isolation_tests_executed"])
        self.assertEqual(set(fixture["provider_clis"]), {"claude", "codex", "cursor", "gemini", "grok"})

if __name__ == "__main__":
    unittest.main()
