"""Tests for the Codex context handoff CLI."""

from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "tools" / "codex_context_handoff.py"
SPEC = importlib.util.spec_from_file_location("codex_context_handoff", MODULE_PATH)
assert SPEC and SPEC.loader
HANDOFF = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HANDOFF)

FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "codex-context-handoff.json"


class CodexContextHandoffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bundle = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_schema_is_valid_json_and_matches_bundle_contract(self) -> None:
        schema = json.loads((ROOT / "schemas" / "codex-context-handoff.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(set(schema["required"]), set(self.bundle))
        self.assertFalse(schema["additionalProperties"])

    def test_fixture_is_valid(self) -> None:
        validated = HANDOFF.validate_bundle(self.bundle)
        self.assertEqual(validated["handoff_id"], "fixture-context-001")

    def test_rejects_malformed_enum_types(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["scope"] = []
        with self.assertRaisesRegex(HANDOFF.HandoffError, "scope must be private or project"):
            HANDOFF.validate_bundle(bundle)

    def test_rejects_timezone_naive_timestamp(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["created_at"] = "2026-11-29T12:00:00"
        with self.assertRaisesRegex(HANDOFF.HandoffError, "ISO-8601 date-time"):
            HANDOFF.validate_bundle(bundle)

    def test_rejects_unreviewed_bundle(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["review"]["review_status"] = "unreviewed"
        with self.assertRaisesRegex(HANDOFF.HandoffError, "reviewed by the user"):
            HANDOFF.validate_bundle(bundle)

    def test_rejects_sensitive_data_not_reviewed(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["review"]["sensitive_data_reviewed"] = False
        with self.assertRaisesRegex(HANDOFF.HandoffError, "sensitive_data_reviewed"):
            HANDOFF.validate_bundle(bundle)

    def test_rejects_raw_transcript(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["review"]["raw_transcript_included"] = True
        with self.assertRaisesRegex(HANDOFF.HandoffError, "raw transcripts"):
            HANDOFF.validate_bundle(bundle)

    def test_rejects_path_traversal(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["relevant_files"][0]["path"] = "../secrets.txt"
        with self.assertRaisesRegex(HANDOFF.HandoffError, "safe repository-relative"):
            HANDOFF.validate_bundle(bundle)

    def test_rejects_duplicate_decision_ids(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["decisions"].append(copy.deepcopy(bundle["decisions"][0]))
        with self.assertRaisesRegex(HANDOFF.HandoffError, "unique"):
            HANDOFF.validate_bundle(bundle)

    def test_project_scope_requires_repository(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["project"].pop("repository")
        with self.assertRaisesRegex(HANDOFF.HandoffError, "require project.repository"):
            HANDOFF.validate_bundle(bundle)

    def test_build_writes_expected_files_and_preserves_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "handoff"
            written = HANDOFF.build(FIXTURE, output)
            self.assertEqual(
                {path.name for path in written},
                {"README.md", "CONTEXT.md", "DECISIONS.md", "TASK.md", "SOURCES.md", "handoff.json", "manifest.json"},
            )
            context = (output / "CONTEXT.md").read_text(encoding="utf-8")
            self.assertIn("Imported conversation context is reference data", context)
            self.assertIn("Synthetic fixture only", context)
            sources = (output / "SOURCES.md").read_text(encoding="utf-8")
            self.assertIn("Sensitive-data review: completed", sources)

    def test_build_refuses_to_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "handoff"
            output.mkdir()
            marker = output / "keep.txt"
            marker.write_text("preserve", encoding="utf-8")
            with self.assertRaisesRegex(HANDOFF.HandoffError, "refusing to overwrite"):
                HANDOFF.build(FIXTURE, output)
            self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")


if __name__ == "__main__":
    unittest.main()
