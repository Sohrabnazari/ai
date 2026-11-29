#!/usr/bin/env python3
"""Regression tests for the secret-safe H0 inventory collector."""
import importlib.util, json, os, tempfile, unittest\nfrom datetime import datetime
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("h0_inventory", ROOT / "tools" / "h0_inventory.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)

def validate_schema(value, schema, root, path="$"):
    if "$ref" in schema:
        target = root
        for part in schema["$ref"].removeprefix("#/").split("/"):
            target = target[part]
        return validate_schema(value, target, root, path)
    expected = schema.get("type")
    expected_types = expected if isinstance(expected, list) else [expected] if expected else []
    checks = {"object": lambda x: isinstance(x, dict), "array": lambda x: isinstance(x, list),
              "string": lambda x: isinstance(x, str), "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
              "boolean": lambda x: isinstance(x, bool), "null": lambda x: x is None}
    if expected_types and not any(checks[t](value) for t in expected_types):
        raise AssertionError(f"{path}: unexpected type")
    if "const" in schema:
        assert value == schema["const"], path
    if "enum" in schema:
        assert value in schema["enum"], path
    if isinstance(value, str):
        assert len(value) >= schema.get("minLength", 0), path
        assert len(value) <= schema.get("maxLength", 10**9), path
        if schema.get("format") == "date-time":
            datetime.fromisoformat(value.replace("Z", "+00:00"))
    if isinstance(value, int) and not isinstance(value, bool):
        assert value >= schema.get("minimum", -10**30), path
    if isinstance(value, list):
        for index, item in enumerate(value):
            validate_schema(item, schema.get("items", {}), root, f"{path}[{index}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            assert key in value, f"{path}.{key} required"
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            assert set(value) <= set(properties), f"{path}: unexpected keys"
        for key, item in value.items():
            if key in properties:
                validate_schema(item, properties[key], root, f"{path}.{key}")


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

    def test_fixture_and_collector_output_match_schema(self):
        schema = json.loads((ROOT / "schemas/h0-inventory.schema.json").read_text())
        fixture = json.loads((ROOT / "tests/platform/fixtures/h0-inventory.example.json").read_text())
        validate_schema(fixture, schema, schema)
        live = MODULE.collect_inventory()
        validate_schema(live, schema, schema)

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
