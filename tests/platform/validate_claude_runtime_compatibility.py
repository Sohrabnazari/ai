#!/usr/bin/env python3
"""Validate the Claude Code compatibility schema and sanitized evidence import."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import runtime


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class RuntimeCompatibilityTests(unittest.TestCase):
    def test_example_is_unverified_and_fails_closed(self):
        snapshot = load(ROOT / "registry/claude-runtime-compatibility.example.json")
        runtime.validate_snapshot(snapshot)
        self.assertEqual(snapshot["authentication"]["status"], "not_tested")
        self.assertTrue(all(x["status"] == "not_run" for x in snapshot["capabilities"].values()))

    def test_preflight_import_only_marks_capabilities_it_measured(self):
        snapshot = runtime.default_snapshot()
        evidence = load(ROOT / "tests/platform/fixtures/claude-preflight-evidence.json")
        result = runtime.import_preflight(snapshot, evidence)
        passed = {name for name, item in result["capabilities"].items() if item["status"] == "passed"}
        self.assertEqual(passed, {"modelSelection", "headlessJson", "boundedEdit", "sessionIdObserved", "structuredOutput"})
        self.assertEqual(result["capabilities"]["subagents"]["status"], "not_run")
        self.assertEqual(result["capabilities"]["worktreeIsolation"]["status"], "not_run")
        self.assertEqual(result["capabilities"]["cancellation"]["status"], "not_run")
        self.assertEqual(result["capabilities"]["sessionResume"]["status"], "not_run")
        self.assertEqual(result["authentication"]["status"], "not_tested")

    def test_import_does_not_copy_session_identifier_or_raw_output(self):
        snapshot = runtime.import_preflight(
            runtime.default_snapshot(),
            load(ROOT / "tests/platform/fixtures/claude-preflight-evidence.json"),
        )
        serialized = json.dumps(snapshot).lower()
        self.assertNotIn("synthetic-session-id-not-real", serialized)
        self.assertNotIn("stdouttext", serialized)
        self.assertNotIn("prompt", serialized)

    def test_missing_session_id_is_not_reported_as_a_failed_capability(self):
        evidence = load(ROOT / "tests/platform/fixtures/claude-preflight-evidence.json")
        evidence.pop("session_id")
        snapshot = runtime.import_preflight(runtime.default_snapshot(), evidence)
        self.assertEqual(snapshot["capabilities"]["sessionIdObserved"]["status"], "not_run")

    def test_schema_covers_every_runtime_capability(self):
        schema = load(ROOT / "schemas/claude-runtime-compatibility.schema.json")
        self.assertEqual(set(schema["properties"]["capabilities"]["required"]), set(runtime.CAPABILITIES))

    def test_malformed_authentication_object_is_rejected(self):
        snapshot = runtime.default_snapshot()
        snapshot["authentication"] = "unknown"
        with self.assertRaises(runtime.RuntimeEvidenceError):
            runtime.validate_snapshot(snapshot)

    def test_api_key_fallback_or_sensitive_fields_are_rejected(self):
        snapshot = runtime.default_snapshot()
        snapshot["authentication"]["apiKeyFallbackAllowed"] = True
        with self.assertRaises(runtime.RuntimeEvidenceError):
            runtime.validate_snapshot(snapshot)
        snapshot = runtime.default_snapshot()
        snapshot["api_key"] = "should-not-exist"
        with self.assertRaises(runtime.RuntimeEvidenceError):
            runtime.validate_snapshot(snapshot)

    def test_invalid_evidence_digest_is_rejected(self):
        snapshot = runtime.default_snapshot()
        evidence = load(ROOT / "tests/platform/fixtures/claude-preflight-evidence.json")
        evidence["stdout_sha256"] = "not-a-digest"
        with self.assertRaises(runtime.RuntimeEvidenceError):
            runtime.import_preflight(snapshot, evidence)

    def test_write_refuses_existing_output_without_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "snapshot.json"
            output.write_text("existing", encoding="utf-8")
            with self.assertRaisesRegex(runtime.RuntimeEvidenceError, "already exists"):
                runtime.write_json(output, runtime.default_snapshot())


if __name__ == "__main__":
    unittest.main()
