#!/usr/bin/env python3
"""Offline regression tests for the H0 evidence bundle validator."""
import copy
import importlib.util
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("h0_evidence", ROOT / "tools/h0_evidence.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
SCHEMA = MODULE.load_json(ROOT / "schemas/h0-spike-evidence.schema.json")
PROVIDER_FIXTURE = MODULE.load_json(ROOT / "tests/platform/fixtures/h0-spike-evidence.example.json")
WORKER_FIXTURE = MODULE.load_json(ROOT / "tests/platform/fixtures/h0-worker-spike.example.json")


def passed(provider, version, scenario):
    environment = {"os": "linux", "architecture": "x86_64"}
    evidence_refs = ["sha256:" + ("a" * 64)]
    if provider == "docker-worker":
        environment["runtime_version"] = "docker-27.0"
        environment["worker_image_digest"] = "registry.example/worker@sha256:" + ("b" * 64)
        artifact = (json.dumps({"synthetic": True}, indent=2, sort_keys=True) + "\\n").encode("utf-8")
        evidence_refs = ["artifact:worker-artifact.json", "sha256:" + hashlib.sha256(artifact).hexdigest()]
    return {
        "provider": provider,
        "provider_version": version,
        "environment": environment,
        "scenario": scenario,
        "status": "passed",
        "command": "provider-cli [prompt redacted]",
        "exit_code": 0,
        "evidence_refs": evidence_refs,
        "observed_at": "2026-11-29T10:00:00Z",
        "notes": "Synthetic test evidence only.",
    }


class H0EvidenceTests(unittest.TestCase):
    def test_not_run_templates_are_valid_but_do_not_pass_gates(self):
        report = MODULE.validate_bundle([
            ROOT / "tests/platform/fixtures/h0-spike-evidence.example.json",
            ROOT / "tests/platform/fixtures/h0-worker-spike.example.json",
        ])
        self.assertEqual(report["record_count"], 2)
        self.assertFalse(report["gates"]["at_least_one_provider_minimum_gate"])
        self.assertFalse(report["gates"]["complete_worker_isolation_gate"])

    def test_passed_record_requires_zero_exit_and_evidence_reference(self):
        record = passed("claude", "2.1.0", "read_only_exploration")
        record["evidence_refs"] = []
        with self.assertRaisesRegex(MODULE.EvidenceError, "exit_code 0 and at least one"):
            MODULE.validate_record(record, SCHEMA, "test.json")

    def test_passed_record_requires_observed_version_and_environment(self):
        record = passed("claude", "NOT_RUN", "read_only_exploration")
        with self.assertRaisesRegex(MODULE.EvidenceError, "observed provider/runtime version"):
            MODULE.validate_record(record, SCHEMA, "test.json")

    def test_secret_like_value_is_rejected(self):
        record = passed("claude", "2.1.0", "read_only_exploration")
        record["notes"] = "api_key=sk-123456789012345678901234567890"
        with self.assertRaisesRegex(MODULE.EvidenceError, "possible secret"):
            MODULE.validate_record(record, SCHEMA, "test.json")

    def test_email_and_private_path_are_rejected(self):
        record = passed("claude", "2.1.0", "read_only_exploration")
        record["operator"] = "operator@example.com"
        with self.assertRaisesRegex(MODULE.EvidenceError, "possible secret"):
            MODULE.validate_record(record, SCHEMA, "test.json")
        record["operator"] = "operator"
        record["notes"] = "Evidence at /home/sohrab/private/log.txt"
        with self.assertRaisesRegex(MODULE.EvidenceError, "possible secret"):
            MODULE.validate_record(record, SCHEMA, "test.json")

    def test_duplicate_provider_version_scenario_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "one.json"
            second = Path(tmp) / "two.json"
            record = passed("claude", "2.1.0", "read_only_exploration")
            first.write_text(json.dumps(record), encoding="utf-8")
            second.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaisesRegex(MODULE.EvidenceError, "duplicate scenario"):
                MODULE.validate_bundle([first, second])

    def test_provider_gate_requires_all_minimum_scenarios_for_one_version(self):
        records = [
            passed("claude", "2.1.0", scenario)
            for scenario in sorted(MODULE.PROVIDER_GATE)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for index, record in enumerate(records):
                path = Path(tmp) / f"{index}.json"
                path.write_text(json.dumps(record), encoding="utf-8")
                paths.append(path)
            report = MODULE.validate_bundle(paths, require_provider_gate=True)
        self.assertTrue(report["gates"]["at_least_one_provider_minimum_gate"])

    def test_provider_gate_does_not_combine_versions(self):
        records = [
            passed("claude", "2.1.0", scenario)
            for scenario in sorted(MODULE.PROVIDER_GATE)[:3]
        ] + [
            passed("claude", "2.2.0", scenario)
            for scenario in sorted(MODULE.PROVIDER_GATE)[3:]
        ]
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for index, record in enumerate(records):
                path = Path(tmp) / f"{index}.json"
                path.write_text(json.dumps(record), encoding="utf-8")
                paths.append(path)
            with self.assertRaisesRegex(MODULE.EvidenceError, "no provider/version"):
                MODULE.validate_bundle(paths, require_provider_gate=True)

    def test_worker_pass_requires_runtime_version_and_pinned_image(self):
        record = passed("docker-worker", "docker-27.0", "non_root_identity")
        record["environment"].pop("worker_image_digest")
        with self.assertRaisesRegex(MODULE.EvidenceError, "name@sha256"):
            MODULE.validate_record(record, SCHEMA, "worker.json")

    def test_worker_pass_rejects_mutable_image_tags(self):
        record = passed("docker-worker", "docker-27.0", "non_root_identity")
        record["environment"]["worker_image_digest"] = "alpine:latest"
        with self.assertRaisesRegex(MODULE.EvidenceError, "name@sha256"):
            MODULE.validate_record(record, SCHEMA, "worker.json")

    def test_worker_gate_does_not_combine_different_image_digests(self):
        scenarios = sorted(MODULE.WORKER_GATE)
        records = [passed("docker-worker", "docker-27.0", item) for item in scenarios]
        for record in records[len(records) // 2:]:
            record["environment"]["worker_image_digest"] = "registry.example/worker@sha256:" + ("c" * 64)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "worker-artifact.json").write_text(json.dumps({"synthetic": True}, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
            paths = []
            for index, record in enumerate(records):
                path = Path(tmp) / f"worker-{index}.json"
                path.write_text(json.dumps(record), encoding="utf-8")
                paths.append(path)
            with self.assertRaisesRegex(MODULE.EvidenceError, "no docker-worker version"):
                MODULE.validate_bundle(paths, require_worker_gate=True)

    def test_worker_gate_requires_every_scenario(self):
        record = copy.deepcopy(WORKER_FIXTURE)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "worker.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaisesRegex(MODULE.EvidenceError, "no docker-worker version"):
                MODULE.validate_bundle([path], require_worker_gate=True)

    def test_artifact_reference_must_exist(self):
        record = passed("claude", "2.1.0", "read_only_exploration")
        record["evidence_refs"] = ["artifact:missing.txt", "sha256:" + ("a" * 64)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaisesRegex(MODULE.EvidenceError, "referenced artifact is missing"):
                MODULE.validate_bundle([path])

    def test_artifact_hash_must_match_file_contents(self):
        record = passed("claude", "2.1.0", "read_only_exploration")
        record["evidence_refs"] = ["artifact:artifact.txt", "sha256:" + ("a" * 64)]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "artifact.txt").write_text("actual evidence", encoding="utf-8")
            path = root / "record.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaisesRegex(MODULE.EvidenceError, "does not match"):
                MODULE.validate_bundle([path])

    def test_artifact_path_traversal_is_rejected(self):
        record = passed("claude", "2.1.0", "read_only_exploration")
        record["evidence_refs"] = ["artifact:../outside.txt", "sha256:" + ("a" * 64)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaisesRegex(MODULE.EvidenceError, "stay inside"):
                MODULE.validate_bundle([path])

    def test_artifact_content_is_scanned_for_secrets(self):
        record = passed("claude", "2.1.0", "read_only_exploration")
        artifact = "api_key=sk-123456789012345678901234567890"
        digest = hashlib.sha256(artifact.encode()).hexdigest()
        record["evidence_refs"] = ["artifact:artifact.txt", "sha256:" + digest]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "artifact.txt").write_text(artifact, encoding="utf-8")
            path = root / "record.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaisesRegex(MODULE.EvidenceError, "possible secret"):
                MODULE.validate_bundle([path])

    def test_directory_input_rejects_symlinked_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target.json"
            target.write_text(json.dumps(PROVIDER_FIXTURE), encoding="utf-8")
            link = root / "link.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(MODULE.EvidenceError, "non-symlink"):
                MODULE.collect_files(None, tmp)

    def test_symlinked_input_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            real_dir = root / "real"
            real_dir.mkdir()
            (real_dir / "record.json").write_text(json.dumps(PROVIDER_FIXTURE), encoding="utf-8")
            linked_dir = root / "linked"
            linked_dir.symlink_to(real_dir, target_is_directory=True)
            with self.assertRaisesRegex(MODULE.EvidenceError, "real directory"):
                MODULE.collect_files(None, str(linked_dir))

    def test_blocked_record_requires_reason(self):
        record = passed("codex", "1.0.0", "read_only_exploration")
        record["status"] = "blocked"
        record.pop("exit_code")
        record.pop("evidence_refs")
        record["notes"] = ""
        with self.assertRaisesRegex(MODULE.EvidenceError, "requires a reason"):
            MODULE.validate_record(record, SCHEMA, "test.json")


if __name__ == "__main__":
    unittest.main()
