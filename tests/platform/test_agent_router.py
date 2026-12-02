#!/usr/bin/env python3
"""Offline tests for deterministic role routing and preflight evidence gates."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.agent_router import load_policy, resolve_route
from tools.claude_code_preflight import main as preflight_main


class AgentRouterTests(unittest.TestCase):
    def make_cli(self, root: Path, model: str = "haiku") -> Path:
        executable = root / "claude"
        executable.write_text(f"#!{sys.executable}\n" + f"""
import json, pathlib, sys
if sys.argv[1:] == ["--version"]:
    print("2.1.257")
    raise SystemExit(0)
selected = sys.argv[sys.argv.index("--model") + 1]
if selected != {model!r}:
    raise SystemExit(5)
pathlib.Path("RESULT.txt").write_text("CLAUDE_AGENT_PREFLIGHT_OK\\\\n", encoding="utf-8")
print(json.dumps({{"session_id": "private-session-id"}}))
""", encoding="utf-8")
        executable.chmod(0o755)
        return executable

    def run_preflight(self, root: Path, model: str) -> Path:
        cli = self.make_cli(root, model)
        evidence = root / f"{model}.evidence.json"
        with patch.dict(os.environ, {"PATH": str(root)}):
            with patch.object(sys, "argv", ["claude_code_preflight.py", "smoke", "--model", model, "--executable", str(cli), "--evidence", str(evidence)]):
                self.assertEqual(preflight_main(), 0)
        return evidence

    def test_advisor_route_requires_matching_opus_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            evidence = self.run_preflight(Path(temporary), "opus")
            policy = load_policy(ROOT / "registry" / "agent-router-profile.json")
            decision = resolve_route("advisor", [evidence], policy)
            self.assertEqual(decision["status"], "allowed")
            self.assertEqual(decision["selected_model_alias"], "opus")
            self.assertFalse(decision["provider_fallback_used"])
            self.assertFalse(decision["model_fallback_used"])
            self.assertFalse(decision["tool_permissions_granted"])
            self.assertFalse(decision["write_scope_granted"])

    def test_haiku_evidence_cannot_unlock_opus_advisor(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            evidence = self.run_preflight(Path(temporary), "haiku")
            policy = load_policy(ROOT / "registry" / "agent-router-profile.json")
            decision = resolve_route("advisor", [evidence], policy)
            self.assertEqual(decision["status"], "blocked")
            self.assertEqual(decision["reason_code"], "runtime_preflight_not_passed")
            self.assertIsNone(decision["selected_model_alias"])

    def test_no_evidence_blocks_without_fallback(self) -> None:
        policy = load_policy(ROOT / "registry" / "agent-router-profile.json")
        decision = resolve_route("implementer", [], policy)
        self.assertEqual(decision["status"], "blocked")
        self.assertEqual(decision["reason_code"], "runtime_preflight_missing")
        self.assertFalse(decision["provider_fallback_used"])
        self.assertFalse(decision["model_fallback_used"])

    def test_unknown_role_is_blocked(self) -> None:
        policy = load_policy(ROOT / "registry" / "agent-router-profile.json")
        decision = resolve_route("self-appointed-advisor", [], policy)
        self.assertEqual(decision["status"], "blocked")
        self.assertEqual(decision["reason_code"], "role_not_configured")

    def test_synthetic_fixture_is_not_accepted_as_operator_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            evidence = Path(temporary) / "synthetic.json"
            evidence.write_text(json.dumps({
                "evidence_kind": "synthetic_fixture", "provider": "claude-code", "model": "opus",
                "scenario": "bounded_workspace_edit", "status": "passed", "cli_version": "fixture"
            }), encoding="utf-8")
            policy = load_policy(ROOT / "registry" / "agent-router-profile.json")
            decision = resolve_route("advisor", [evidence], policy)
            self.assertEqual(decision["status"], "blocked")
            self.assertEqual(decision["reason_code"], "invalid_preflight_evidence")

    def test_raw_session_id_is_not_written_to_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            evidence = self.run_preflight(Path(temporary), "haiku")
            content = evidence.read_text(encoding="utf-8")
            self.assertNotIn("private-session-id", content)
            payload = json.loads(content)
            self.assertEqual(payload["session_id_sha256"], hashlib.sha256(b"private-session-id").hexdigest())


if __name__ == "__main__":
    unittest.main()
