#!/usr/bin/env python3
"""Regression tests for the Claude CLI capability evidence contract."""
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import claude_cli_compatibility as matrix


class RuntimeMatrixTests(unittest.TestCase):
    def snapshot(self):
        return matrix.create_snapshot(
            "2.1.300",
            os_name="linux",
            architecture="x86_64",
            captured_at="2026-11-29T12:00:00Z",
        )

    def test_example_fixture_is_valid_and_all_capabilities_are_unrun(self):
        fixture = ROOT / "registry" / "claude-cli-compatibility.example.json"
        data = json.loads(fixture.read_text(encoding="utf-8"))
        matrix.validate_snapshot(data)
        self.assertEqual(matrix.report(data)["status_counts"]["not_run"], 5)
        self.assertFalse(matrix.report(data)["runtime_verified"])

    def test_schema_file_is_valid_json(self):
        schema = ROOT / "schemas" / "claude-cli-compatibility-evidence.schema.json"
        data = json.loads(schema.read_text(encoding="utf-8"))
        self.assertEqual(data["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("sessions", data["properties"]["capabilities"]["required"])

    def test_naive_timestamp_is_rejected(self):
        data = self.snapshot()
        data["captured_at"] = "2026-11-29T12:00:00"
        with self.assertRaises(matrix.MatrixError):
            matrix.validate_snapshot(data)

    def test_missing_capability_is_rejected(self):
        data = self.snapshot()
        del data["capabilities"]["worktrees"]
        with self.assertRaises(matrix.MatrixError):
            matrix.validate_snapshot(data)

    def test_unrun_capability_cannot_claim_evidence(self):
        data = self.snapshot()
        data["capabilities"]["sessions"]["evidence_sha256"] = "a" * 64
        with self.assertRaises(matrix.MatrixError):
            matrix.validate_snapshot(data)

    def test_passed_capability_requires_timestamp_and_digest(self):
        data = self.snapshot()
        data["capabilities"]["sessions"] = {"status": "passed", "evidence_level": "smoke_tested"}
        with self.assertRaises(matrix.MatrixError):
            matrix.validate_snapshot(data)

    def test_privacy_flags_cannot_be_enabled(self):
        data = self.snapshot()
        data["privacy"]["credentials_saved"] = True
        with self.assertRaises(matrix.MatrixError):
            matrix.validate_snapshot(data)

    def test_record_stores_only_digest_not_evidence_contents(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "redacted-evidence.json"
            evidence.write_text('{"result":"passed","note":"redacted"}', encoding="utf-8")
            data = matrix.record_evidence(self.snapshot(), "sessions", "passed", evidence,
                                          tested_at="2026-11-29T12:30:00Z")
            record = data["capabilities"]["sessions"]
            self.assertEqual(record["evidence_sha256"], hashlib.sha256(evidence.read_bytes()).hexdigest())
            self.assertNotIn("redacted", json.dumps(data))
            self.assertEqual(matrix.report(data)["status_counts"]["passed"], 1)

    def test_record_rejects_empty_or_missing_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "empty.json"
            evidence.write_text("", encoding="utf-8")
            with self.assertRaises(matrix.MatrixError):
                matrix.record_evidence(self.snapshot(), "sessions", "passed", evidence)

    def test_create_snapshot_file_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "snapshot.json"
            target.write_text("preserve", encoding="utf-8")
            with self.assertRaises(matrix.MatrixError):
                matrix.create_snapshot_file(target, self.snapshot())
            self.assertEqual(target.read_text(encoding="utf-8"), "preserve")

    def test_cli_version_capture_uses_only_version_command(self):
        runner = Mock(return_value=Mock(returncode=0, stdout="2.1.300 (Claude Code)\n", stderr=""))
        version = matrix.capture_cli_version(
            "claude", which=lambda _: "/usr/bin/claude", runner=runner
        )
        self.assertEqual(version, "2.1.300 (Claude Code)")
        runner.assert_called_once_with(
            ["/usr/bin/claude", "--version"],
            text=True, capture_output=True, timeout=15, check=False
        )

    def test_cli_version_capture_fails_closed_if_missing(self):
        with self.assertRaises(matrix.MatrixError):
            matrix.capture_cli_version("claude", which=lambda _: None)

    def test_snapshot_write_uses_private_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "snapshot.json"
            matrix.write_snapshot(target, self.snapshot())
            if os.name != "nt":
                self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            matrix.validate_snapshot(json.loads(target.read_text(encoding="utf-8")))

    def test_report_never_claims_verified_until_all_five_pass(self):
        data = self.snapshot()
        with tempfile.TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "evidence.txt"
            evidence.write_text("sanitized test result", encoding="utf-8")
            for capability in matrix.CAPABILITIES[:4]:
                matrix.record_evidence(data, capability, "passed", evidence,
                                       tested_at="2026-11-29T12:30:00Z")
        self.assertFalse(matrix.report(data)["runtime_verified"])
        with tempfile.TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "evidence.txt"
            evidence.write_text("sanitized test result", encoding="utf-8")
            matrix.record_evidence(data, "structured_output", "passed", evidence,
                                   tested_at="2026-11-29T12:30:00Z")
        self.assertTrue(matrix.report(data)["runtime_verified"])


if __name__ == "__main__":
    unittest.main()
