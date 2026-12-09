#!/usr/bin/env python3
"""Offline regression tests for the H0-02 worker suite. No Docker daemon is used."""
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("h0_worker_suite", ROOT / "tools" / "h0_worker_suite.py")
SUITE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(SUITE)
sys.path.insert(0, str(ROOT / "tools"))
import h0_evidence  # noqa: E402

IMAGE = "registry.example/worker@sha256:" + "b" * 64
GATE = sorted(h0_evidence.WORKER_GATE)


def record(scenario: str, status: str = "passed") -> dict:
    return SUITE.probe.evidence_record(scenario, status, "29.0.0", IMAGE, 0, "synthetic")


class WorkerArgsTests(unittest.TestCase):
    def test_hardened_flags_labels_and_mounts(self):
        args = SUITE.worker_args(IMAGE, "n", "suite1", "task1", "true",
                                 [(Path("/srv/ws"), "/workspace")], 1000, 1000, {"K": "v"})
        joined = " ".join(args)
        for required in ("--network none", "--read-only", "--user 1000:1000", "--cap-drop ALL",
                         "--security-opt no-new-privileges:true", "--pids-limit 64",
                         "--memory 256m", "--memory-swap 256m", "--cpus 1", "--ulimit nofile=256:256",
                         "--label io.h0.suite=suite1", "--label io.h0.task=task1",
                         "type=bind,source=/srv/ws,target=/workspace"):
            self.assertIn(required, joined)
        self.assertNotIn("docker.sock", joined)
        self.assertNotIn("--privileged", joined)
        self.assertEqual(args[args.index("--entrypoint") + 1:args.index("--entrypoint") + 3], ["sh", IMAGE])


class SuiteGuardTests(unittest.TestCase):
    def test_requires_pinned_image(self):
        with self.assertRaises(SUITE.ProbeError):
            SUITE.run_suite("busybox:latest", None)

    def test_requires_non_root(self):
        with patch.object(SUITE.os, "getuid", return_value=0):
            with self.assertRaisesRegex(SUITE.ProbeError, "non-root"):
                SUITE.run_suite(IMAGE, None)

    def test_cli_requires_disposable_host_acknowledgement(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(sys, "argv", ["h0_worker_suite.py", "--image", IMAGE, "--evidence-dir", directory]):
            self.assertEqual(SUITE.main(), 2)


class BundleTests(unittest.TestCase):
    def write(self, directory: Path, statuses: dict[str, str]) -> list[str]:
        records = [record(s, statuses.get(s, "passed")) for s in GATE]
        artifacts = {s: {"synthetic": s} for s in GATE if s != "artifact_capture"}
        return SUITE.write_bundle(directory, records, artifacts)

    def test_complete_passing_bundle_meets_worker_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "evidence"
            paths = self.write(output, {})
            for path in paths:
                self.assertEqual(Path(path).stat().st_mode & 0o777, 0o600)
            report = h0_evidence.validate_bundle(sorted(output.glob("*.json")), require_worker_gate=True)
        self.assertTrue(report["gates"]["complete_worker_isolation_gate"])

    def test_one_failed_scenario_fails_the_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "evidence"
            self.write(output, {"network_egress": "failed"})
            failed = json.loads((output / "network_egress.json").read_text())
            self.assertEqual(failed["evidence_refs"], [])
            with self.assertRaises(h0_evidence.EvidenceError):
                h0_evidence.validate_bundle(sorted(output.glob("*.json")), require_worker_gate=True)

    def test_refuses_non_empty_evidence_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            (output / "stale.json").write_text("{}")
            with self.assertRaisesRegex(SUITE.ProbeError, "empty"):
                self.write(output, {})

    def test_artifacts_hash_matches_references(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "evidence"
            self.write(output, {})
            stored = json.loads((output / "crash_recovery.json").read_text())
            artifact = output / stored["evidence_refs"][0].split(":", 1)[1]
            self.assertEqual(stored["evidence_refs"][1], "sha256:" + SUITE.sha256_file(artifact))


class GitIsolationTests(unittest.TestCase):
    def test_host_git_ignores_user_config_and_hooks(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            home = base / "home"
            home.mkdir()
            (home / ".gitconfig").write_text("[user]\n\tname = leaked-user\n")
            repo, sha = SUITE._new_repo(base, home)
            hook = repo / ".git" / "hooks" / "pre-commit"
            hook.write_text("#!/bin/sh\nexit 1\n")
            os.chmod(hook, 0o755)
            worktree, pointer = SUITE._allocate(repo, sha, "t", home)
            (worktree / "f.txt").write_text("x\n")
            commit = SUITE._commit_all(worktree, "task", home)
            author = SUITE.git(repo, "log", "-1", "--format=%an", commit, home=home).stdout.strip()
        self.assertEqual(author, "h0-probe")
        self.assertEqual(len(pointer), 64)


if __name__ == "__main__":
    unittest.main()
