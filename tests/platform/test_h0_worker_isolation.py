#!/usr/bin/env python3
"""Offline regression tests for the H0 Docker worker-isolation probe."""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("h0_worker_isolation", ROOT / "tools" / "h0_worker_isolation.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)

IMAGE = "registry.example/worker@sha256:" + "a" * 64


class WorkerIsolationProbeTests(unittest.TestCase):
    def test_rejects_mutable_or_unpinned_image(self):
        for image in ("alpine:3.21", "alpine", "repo@sha256:abcd"):
            with self.subTest(image=image), self.assertRaises(MODULE.ProbeError):
                MODULE.validate_image_ref(image)

    def test_requires_non_root_host_user(self):
        with patch.object(MODULE.os, "getuid", return_value=0):
            with self.assertRaisesRegex(MODULE.ProbeError, "non-root"):
                MODULE.run_smoke(IMAGE)

    def test_create_args_include_restrictive_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            args = MODULE.build_create_args(IMAGE, Path(directory), 1000, 1000, "probe")
        joined = " ".join(args)
        for required in ("--network none", "--read-only", "--user 1000:1000",
                         "--cap-drop ALL", "--security-opt no-new-privileges:true",
                         "--pids-limit 64", "--memory 256m", "--cpus 1",
                         "--entrypoint sh"):
            self.assertIn(required, joined)
        self.assertNotIn("docker.sock", joined)
        self.assertIn(IMAGE, args)

    def test_inspect_rejects_unrestricted_configuration(self):
        payload = [{
            "Config": {"User": "0:0"},
            "HostConfig": {
                "NetworkMode": "bridge", "ReadonlyRootfs": False, "CapDrop": [],
                "SecurityOpt": [], "PidsLimit": 0, "Memory": 0, "NanoCpus": 0,
            },
            "Mounts": [],
        }]
        with patch.object(MODULE, "run_docker", return_value=type("R", (), {"stdout": json.dumps(payload)})()):
            with tempfile.TemporaryDirectory() as directory:
                with self.assertRaisesRegex(MODULE.ProbeError, "configuration check failed"):
                    MODULE.inspect_container("id", Path(directory))

    def test_inspect_accepts_only_workspace_bind_and_hardened_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory).resolve()
            payload = [{
                "Config": {"User": "1000:1000"},
                "HostConfig": {
                    "NetworkMode": "none", "ReadonlyRootfs": True, "CapDrop": ["ALL"],
                    "SecurityOpt": ["no-new-privileges:true"], "PidsLimit": 64,
                    "Memory": 256 * 1024 * 1024, "NanoCpus": 1_000_000_000,
                },
                "Mounts": [{"Type": "bind", "Source": str(workspace),
                            "Destination": "/workspace", "RW": True},
                            {"Type": "tmpfs", "Source": "", "Destination": "/tmp", "RW": True}],
            }]
            result = type("R", (), {"stdout": json.dumps(payload)})()
            with patch.object(MODULE, "run_docker", return_value=result):
                checks = MODULE.inspect_container("id", workspace)
        self.assertTrue(all(checks.values()))

    def test_evidence_uses_existing_h0_scenario_contract_and_redacted_command(self):
        record = MODULE.evidence_record("non_root_identity", "passed", "27.0.3", IMAGE, 0, "ok")
        self.assertEqual(record["provider"], "docker-worker")
        self.assertEqual(record["scenario"], "non_root_identity")
        self.assertNotIn(str(Path.home()), record["command"])
        self.assertEqual(record["environment"]["worker_image_digest"], IMAGE)

    def test_evidence_files_are_exclusive_and_owner_only(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "evidence"
            record = MODULE.evidence_record("non_root_identity", "passed", "27.0.3", IMAGE, 0, "ok")
            paths = MODULE.write_evidence(output, [record], {"synthetic": True})
            file_path = Path(paths[0])
            self.assertEqual(file_path.stat().st_mode & 0o777, 0o600)
            stored = json.loads(file_path.read_text())
            self.assertEqual(stored["status"], "passed")
            self.assertEqual(stored["evidence_refs"][0], "artifact:artifacts/worker-smoke-artifact.json")
            artifact_record = json.loads((output / "artifact_capture.json").read_text())
            self.assertEqual(artifact_record["status"], "passed")
            self.assertEqual(artifact_record["evidence_refs"][0], "artifact:artifacts/worker-smoke-artifact.json")
            artifact = output / "artifacts" / "worker-smoke-artifact.json"
            self.assertTrue(artifact.is_file())
            self.assertEqual(artifact.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(MODULE.ProbeError):
                MODULE.write_evidence(output, [record], {"synthetic": True})

    def test_rejects_remote_docker_hosts(self):
        for endpoint in ("ssh://production.example", "tcp://10.0.0.5:2376", "https://docker.example"):
            with self.subTest(endpoint=endpoint), patch.dict(os.environ, {"DOCKER_HOST": endpoint}, clear=True):
                with self.assertRaisesRegex(MODULE.ProbeError, "remote Docker hosts are disabled"):
                    MODULE.minimal_env()

    def test_rejects_non_default_docker_context(self):
        with patch.dict(os.environ, {"DOCKER_CONTEXT": "production"}, clear=True):
            with self.assertRaisesRegex(MODULE.ProbeError, "custom Docker contexts are disabled"):
                MODULE.minimal_env()

    def test_forces_local_default_context_when_no_host_is_set(self):
        with patch.dict(os.environ, {"PATH": "/usr/bin"}, clear=True):
            self.assertEqual(MODULE.minimal_env(), {"PATH": "/usr/bin", "DOCKER_CONTEXT": "default"})

    def test_minimal_environment_does_not_forward_provider_or_proxy_secrets(self):
        with patch.dict(os.environ, {
            "PATH": "/usr/bin", "HOME": "/home/operator",
            "ANTHROPIC_API_KEY": "do-not-forward", "HTTPS_PROXY": "http://proxy-secret",
            "DOCKER_HOST": "unix:///run/user/1000/docker.sock",
        }, clear=True):
            self.assertEqual(MODULE.minimal_env(), {
                "PATH": "/usr/bin", "HOME": "/home/operator",
                "DOCKER_HOST": "unix:///run/user/1000/docker.sock",
            })


if __name__ == "__main__":
    unittest.main()
