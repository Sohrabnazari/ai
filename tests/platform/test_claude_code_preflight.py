#!/usr/bin/env python3
"""Offline tests for the Claude Code preflight runner."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.claude_code_preflight import main


class ClaudeCodePreflightTests(unittest.TestCase):
    def make_cli(self, root: Path, body: str) -> Path:
        executable = root / "claude"
        executable.write_text(f"#!{sys.executable}\n" + body, encoding="utf-8")
        executable.chmod(0o755)
        return executable

    def test_doctor_reports_version_without_environment(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cli = self.make_cli(root, """
import sys
if sys.argv[1:] == ["--version"]:
    print("2.1.257")
    raise SystemExit(0)
raise SystemExit(2)
""")
            with patch.dict(os.environ, {"PATH": str(root)}):
                self.assertEqual(main_from(["doctor", "--executable", str(cli)]), 0)

    def test_smoke_passes_only_when_expected_file_is_changed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cli = self.make_cli(root, """
import json, pathlib, sys
if sys.argv[1:] == ["--version"]:
    print("2.1.257")
    raise SystemExit(0)
pathlib.Path("RESULT.txt").write_text("CLAUDE_AGENT_PREFLIGHT_OK\\n", encoding="utf-8")
print(json.dumps({"session_id": "fixture-session", "result": "done"}))
""")
            evidence = root / "evidence.json"
            with patch.dict(os.environ, {"PATH": str(root)}):
                self.assertEqual(
                    main_from(["smoke", "--executable", str(cli), "--evidence", str(evidence)]),
                    0,
                )
            payload = json.loads(evidence.read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "passed")
            self.assertEqual(payload["model"], "haiku")
            self.assertEqual(payload["changed_file"], "RESULT.txt")
            self.assertNotIn("stdout", payload)
            self.assertNotIn("stderr", payload)
            self.assertEqual(payload["session_id_sha256"], hashlib.sha256(b"fixture-session").hexdigest())
            self.assertNotIn("fixture-session", evidence.read_text(encoding="utf-8"))
            if os.name != "nt":
                self.assertEqual(stat.S_IMODE(evidence.stat().st_mode), 0o600)

    def test_smoke_accepts_opus_alias_for_advisor_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cli = self.make_cli(root, """
import json, pathlib, sys
if sys.argv[1:] == ["--version"]:
    print("2.1.257")
    raise SystemExit(0)
if sys.argv[sys.argv.index("--model") + 1] != "opus":
    raise SystemExit(4)
pathlib.Path("RESULT.txt").write_text("CLAUDE_AGENT_PREFLIGHT_OK\\n", encoding="utf-8")
print(json.dumps({"session_id": "advisor-fixture"}))
""")
            evidence = root / "opus-evidence.json"
            with patch.dict(os.environ, {"PATH": str(root)}):
                self.assertEqual(main_from(["smoke", "--model", "opus", "--executable", str(cli), "--evidence", str(evidence)]), 0)
            payload = json.loads(evidence.read_text(encoding="utf-8"))
            self.assertEqual(payload["model"], "opus")
            self.assertEqual(payload["evidence_kind"], "operator_preflight")

    def test_evidence_output_refuses_to_overwrite_existing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cli = self.make_cli(root, """
import json, pathlib, sys
if sys.argv[1:] == ["--version"]:
    print("2.1.257")
    raise SystemExit(0)
pathlib.Path("RESULT.txt").write_text("CLAUDE_AGENT_PREFLIGHT_OK\\n", encoding="utf-8")
print(json.dumps({"session_id": "fixture-session"}))
""")
            evidence = root / "evidence.json"
            evidence.write_text("keep-me", encoding="utf-8")
            with patch.dict(os.environ, {"PATH": str(root)}):
                self.assertEqual(main_from(["smoke", "--executable", str(cli), "--evidence", str(evidence)]), 1)
            self.assertEqual(evidence.read_text(encoding="utf-8"), "keep-me")

    def test_malformed_output_fails_without_persisting_raw_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cli = self.make_cli(root, """
import sys
if sys.argv[1:] == ["--version"]:
    print("2.1.257")
else:
    print("not-json")
""")
            evidence = root / "evidence.json"
            with patch.dict(os.environ, {"PATH": str(root)}):
                self.assertEqual(
                    main_from(["smoke", "--executable", str(cli), "--evidence", str(evidence)]),
                    1,
                )
            payload = json.loads(evidence.read_text(encoding="utf-8"))
            self.assertEqual(payload["reason"], "malformed_json_output")
            self.assertNotIn("not-json", evidence.read_text(encoding="utf-8"))

    def test_missing_executable_fails_closed(self) -> None:
        with patch.dict(os.environ, {"PATH": ""}):
            self.assertEqual(main_from(["doctor", "--executable", "missing-claude"]), 1)


def main_from(arguments: list[str]) -> int:
    import sys
    with patch.object(sys, "argv", ["claude_code_preflight.py", *arguments]):
        return main()


if __name__ == "__main__":
    unittest.main()
