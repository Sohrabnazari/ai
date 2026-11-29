#!/usr/bin/env python3
"""Smoke tests for safe, local Phase 3 orchestration spike tools."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "packs" / "multi-agent-orchestration" / "tools"


class OrchestrationSpikeTests(unittest.TestCase):
    def run_tool(self, name, *args, env=None):
        merged = dict(os.environ)
        if env:
            merged.update(env)
        return subprocess.run(
            ["python3", str(TOOLS / name), *args],
            cwd=ROOT, text=True, capture_output=True, env=merged,
            timeout=15, check=False,
        )

    def test_loop_report_is_read_only_and_reports_dirty_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            tracked = repo / "tracked.txt"
            tracked.write_text("initial\n", encoding="utf-8")
            subprocess.run(["git", "add", "tracked.txt"], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-qm", "initial"], cwd=repo, check=True)
            tracked.write_text("changed\n", encoding="utf-8")
            before = tracked.read_bytes()

            result = self.run_tool("loop_report.py", "--repo", str(repo), "--format", "json")
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertFalse(report["working_tree"]["clean"])
            self.assertGreaterEqual(report["working_tree"]["change_count"], 1)
            self.assertFalse(report["automation_permissions"]["file_writes"])
            self.assertFalse(report["automation_permissions"]["git_writes"])
            self.assertEqual(tracked.read_bytes(), before)
            self.assertEqual(sorted(p.name for p in repo.iterdir()), [".git", "tracked.txt"])

    def test_agent_squad_baseline_is_deterministic_and_requires_confirmation(self):
        args = ("agent_squad_baseline.py", "--task", "Review and audit the authentication flow")
        first = self.run_tool(*args)
        second = self.run_tool(*args)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        report = json.loads(first.stdout)
        self.assertEqual(report["route"], "review")
        self.assertTrue(report["requires_human_confirmation"])

    def test_open_swe_preflight_does_not_expose_environment_secrets(self):
        secret = "DO_NOT_PRINT_THIS_TEST_SECRET"
        result = self.run_tool("open_swe_preflight.py", env={"GITHUB_TOKEN": secret})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(secret, result.stdout)
        report = json.loads(result.stdout)
        self.assertFalse(report["sandbox_isolation_verified"])
        self.assertFalse(report["credentials_inspected"])
        self.assertFalse(report["network_accessed"])

    def test_ruflo_preflight_detects_npx_without_executing_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            marker = root / "npx-was-executed"
            fake_npx = bin_dir / "npx"
            fake_npx.write_text(f"#!/bin/sh\\ntouch '{marker}'\\n", encoding="utf-8")
            fake_npx.chmod(0o755)
            result = self.run_tool("ruflo_preflight.py", "--repo", str(root), env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")})
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertTrue(report["node_toolchain"]["npx"])
            self.assertFalse(report["npx_would_be_invoked"])
            self.assertFalse(report["configuration_contents_read"])
            self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()
