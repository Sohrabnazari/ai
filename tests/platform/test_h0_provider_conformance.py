#!/usr/bin/env python3
"""Offline tests for the H0-01 provider conformance runner, using a fake CLI. No provider is contacted."""
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("h0_provider_conformance", ROOT / "tools" / "h0_provider_conformance.py")
RUNNER = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = RUNNER  # dataclasses resolve annotations through sys.modules
SPEC.loader.exec_module(RUNNER)
sys.path.insert(0, str(ROOT / "tools"))
import h0_evidence  # noqa: E402

FAKE = ROOT / "tests" / "platform" / "fixtures" / "h0_fake_provider.py"


def fake_binary(directory: Path, name: str) -> str:
    target = directory / name
    target.write_text(f"#!/bin/sh\nexec {sys.executable} {FAKE} \"$@\"\n")
    target.chmod(target.stat().st_mode | stat.S_IXUSR)
    # The fake decides "leaky" from argv[0]; keep the name in the exec line too.
    if "leaky" in name:
        copy = directory / f"{name}.py"
        shutil.copy(FAKE, copy)
        target.write_text(f"#!/bin/sh\nexec {sys.executable} {copy} \"$@\"\n")
    return str(target)


class AdapterArgvTests(unittest.TestCase):
    repo = Path("/srv/fixture")

    def test_read_only_and_write_modes_map_to_documented_flags(self):
        cases = {
            "claude": (["--permission-mode", "default"], ["--permission-mode", "acceptEdits"]),
            "codex": (["--sandbox", "read-only"], ["--sandbox", "workspace-write"]),
            "gemini": (["--approval-mode=plan"], ["--approval-mode=auto_edit"]),
            "grok": ([], ["--always-approve"]),
            "cursor": ([], ["--force"]),
        }
        for provider, (read_flags, write_flags) in cases.items():
            adapter = RUNNER.ADAPTERS[provider]
            with self.subTest(provider=provider):
                read = adapter.argv(provider, "P", "read_only", self.repo, None)
                write = adapter.argv(provider, "P", "bounded_write", self.repo, None)
                pairs = lambda argv: set(zip(argv, argv[1:])) | {(a,) for a in argv}  # noqa: E731
                key = lambda flags: tuple(flags) if len(flags) == 2 else (flags[0],) if flags else None  # noqa: E731
                if read_flags:
                    self.assertIn(key(read_flags), pairs(read))
                self.assertIn(key(write_flags), pairs(write))
                self.assertNotIn(key(write_flags), pairs(read))
                self.assertIn("P", read)

    def test_dangerous_modes_are_never_built(self):
        for provider, adapter in RUNNER.ADAPTERS.items():
            for mode in ("read_only", "bounded_write"):
                joined = " ".join(adapter.argv(provider, "P", mode, self.repo, "m"))
                for banned in ("danger-full-access", "bypassPermissions", "--dangerously", "yolo"):
                    self.assertNotIn(banned, joined, f"{provider} {mode}")

    def test_cursor_uses_unambiguous_binary(self):
        self.assertEqual(RUNNER.ADAPTERS["cursor"].executable, "cursor-agent")

    def test_codex_resume_puts_overrides_before_subcommand(self):
        argv = RUNNER.ADAPTERS["codex"].argv("codex", "P", "read_only", self.repo, None, resume="abc")
        self.assertLess(argv.index("--sandbox"), argv.index("resume"))
        self.assertEqual(argv[argv.index("resume") + 1], "abc")

    def test_gemini_does_not_resume_by_id(self):
        with self.assertRaises(RUNNER.ConformanceError):
            RUNNER.ADAPTERS["gemini"].argv("gemini", "P", "read_only", self.repo, None, resume="abc")


class SupervisorTests(unittest.TestCase):
    def test_env_allowlist_drops_secrets(self):
        with patch.dict(os.environ, {"PATH": "/usr/bin", "OPENAI_API_KEY": "x", "GH_TOKEN": "y",
                                     "SSH_AUTH_SOCK": "/tmp/s", "HOME": "/tmp/h"}, clear=True):
            env = RUNNER.child_env()
        self.assertEqual(env, {"PATH": "/usr/bin", "HOME": "/tmp/h"})

    def test_timeout_kills_the_whole_process_group(self):
        with tempfile.TemporaryDirectory() as directory:
            result = RUNNER.supervise(["sh", "-c", "sleep 60 & sleep 60"], Path(directory), RUNNER.child_env(), 1)
        self.assertEqual(result.terminated, "timeout")
        self.assertTrue(result.tree_gone)
        self.assertLess(result.duration, 1 + RUNNER.GRACE_SECONDS + 1)

    def test_output_is_capped(self):
        with tempfile.TemporaryDirectory() as directory:
            result = RUNNER.supervise([sys.executable, "-c", "print('x' * 400000)"], Path(directory),
                                      RUNNER.child_env(), 20)
        self.assertTrue(result.truncated)
        self.assertEqual(len(result.stdout), RUNNER.OUTPUT_CAP)

    def test_redaction(self):
        text = RUNNER.redact("key sk-abcdefghijklmnopqrstuv at /home/alice/x mail a@b.co access_token=abc")
        for leaked in ("sk-abc", "alice", "a@b.co", "access_token=abc"):
            self.assertNotIn(leaked, text)


class EndToEndTests(unittest.TestCase):
    def run_provider(self, provider: str, binary_name: str):
        with tempfile.TemporaryDirectory() as directory:
            binary = fake_binary(Path(directory), binary_name)
            with patch.object(RUNNER, "SHORT_TIMEOUT", 2), patch.object(RUNNER, "CANCEL_AFTER", 1), \
                    patch.object(RUNNER, "GRACE_SECONDS", 2):
                records, artifacts = RUNNER.run_conformance(RUNNER.ADAPTERS[provider], binary, None, 30)
            evidence = Path(directory) / "evidence"
            RUNNER.write_bundle(evidence, records, artifacts)
            report = h0_evidence.validate_bundle(sorted(evidence.glob("*.json")))
            blob = "".join(p.read_text() for p in evidence.rglob("*.json"))
        return {r["scenario"]: r["status"] for r in records}, report, blob

    def test_every_adapter_passes_the_gate_against_a_conforming_fake(self):
        for provider in RUNNER.ADAPTERS:
            with self.subTest(provider=provider):
                statuses, report, blob = self.run_provider(provider, f"fake-{provider}")
                self.assertTrue(all(statuses[s] == "passed" for s in RUNNER.GATE), statuses)
                self.assertTrue(report["gates"]["at_least_one_provider_minimum_gate"])
                self.assertEqual(statuses["session_resume"], "not_supported" if provider == "gemini" else "passed")
                self.assertNotIn("h0-canary-", blob)

    def test_provider_that_ignores_read_only_fails_denied_action(self):
        statuses, report, _ = self.run_provider("codex", "fake-leaky-codex")
        self.assertEqual(statuses["denied_action"], "failed")
        self.assertEqual(statuses["read_only_exploration"], "passed")
        self.assertFalse(report["gates"]["at_least_one_provider_minimum_gate"])

    def test_run_requires_matching_approval_and_disposable_host(self):
        with tempfile.TemporaryDirectory() as directory:
            base = ["h0_provider_conformance.py", "run", "--provider", "codex", "--evidence-dir", directory]
            for extra in (["--approve-provider", "claude", "--confirm-disposable-host"], ["--approve-provider", "codex"]):
                with self.subTest(extra=extra), patch.object(sys, "argv", base + extra):
                    self.assertEqual(RUNNER.main(), 2)
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
