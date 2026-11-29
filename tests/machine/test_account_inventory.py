#!/usr/bin/env python3
"""Regression tests for the local-private provider account inventory."""
import copy
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("account_inventory", ROOT / "installer" / "accounts.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "account-entitlement-snapshot.example.json"


class AccountInventoryTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_synthetic_snapshot_validates(self):
        self.assertEqual(MODULE.validate_snapshot(self.snapshot)["schema_version"], "1.0.0")

    def test_template_is_unknown_and_contains_no_account_claim(self):
        snapshot = MODULE.validate_snapshot(MODULE.template_snapshot())
        self.assertEqual(snapshot["plan"]["tier"], "unknown")
        self.assertEqual(snapshot["authentication"]["state"], "unknown")
        self.assertEqual(snapshot["account_state"], "unknown")

    def test_camel_case_secret_fields_are_rejected(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["authentication"]["accessToken"] = "not-a-real-token"
        with self.assertRaises(MODULE.InventoryError):
            MODULE.validate_snapshot(snapshot)

    def test_camel_case_private_key_normalization_is_rejected(self):
        with self.assertRaises(MODULE.InventoryError):
            MODULE.reject_private_fields({"accessToken": "placeholder"})

    def test_nested_account_identity_fields_are_rejected(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["plan"]["account_id"] = "private"
        with self.assertRaises(MODULE.InventoryError):
            MODULE.validate_snapshot(snapshot)

    def test_email_cannot_be_used_as_an_alias(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["account_ref"] = "person@example.invalid"
        with self.assertRaises(MODULE.InventoryError):
            MODULE.validate_snapshot(snapshot)

    def test_non_authoritative_usage_cannot_claim_available_quota(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["usage"] = {"state": "available", "source": "runtime_signal", "confidence": "observed"}
        with self.assertRaises(MODULE.InventoryError):
            MODULE.validate_snapshot(snapshot)

    def test_credential_like_values_are_rejected(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["source"] = "sk-ant-abcdefghijklmnop"
        with self.assertRaises(MODULE.InventoryError):
            MODULE.validate_snapshot(snapshot)

    def test_add_list_and_show_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory) / "accounts"
            result = MODULE.add_snapshot(FIXTURE, data_dir)
            self.assertTrue(result["stored"])
            self.assertFalse(result["credentials_stored"])
            rows = MODULE.list_accounts(data_dir)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["account_ref"], self.snapshot["account_ref"])
            self.assertEqual(MODULE.show_account(self.snapshot["account_ref"], data_dir), self.snapshot)

    def test_add_refuses_to_overwrite_existing_alias(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory) / "accounts"
            MODULE.add_snapshot(FIXTURE, data_dir)
            original = (data_dir / f"{self.snapshot['account_ref']}.json").read_bytes()
            with self.assertRaises(MODULE.InventoryError):
                MODULE.add_snapshot(FIXTURE, data_dir)
            self.assertEqual((data_dir / f"{self.snapshot['account_ref']}.json").read_bytes(), original)

    @unittest.skipUnless(os.name == "posix", "POSIX permission bits are not portable")
    def test_storage_uses_owner_only_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory) / "accounts"
            MODULE.add_snapshot(FIXTURE, data_dir)
            self.assertEqual(data_dir.stat().st_mode & 0o777, 0o700)
            stored = data_dir / f"{self.snapshot['account_ref']}.json"
            self.assertEqual(stored.stat().st_mode & 0o777, 0o600)

    def test_symlinked_snapshot_input_is_refused(self):
        if not hasattr(os, "symlink"):
            self.skipTest("Symlinks are unavailable")
        with tempfile.TemporaryDirectory() as directory:
            link = Path(directory) / "snapshot.json"
            link.symlink_to(FIXTURE)
            with self.assertRaises(MODULE.InventoryError):
                MODULE.load_snapshot(link)

    def test_repository_storage_is_refused(self):
        with self.assertRaises(MODULE.InventoryError):
            MODULE.ensure_private_directory(ROOT / ".private-test-inventory")

    def test_symlinked_inventory_directory_is_refused(self):
        if not hasattr(os, "symlink"):
            self.skipTest("Symlinks are unavailable")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target"
            target.mkdir()
            link = root / "link"
            link.symlink_to(target, target_is_directory=True)
            with self.assertRaises(MODULE.InventoryError):
                MODULE.ensure_private_directory(link)

    def test_doctor_does_not_inspect_provider_authentication(self):
        with tempfile.TemporaryDirectory() as directory:
            report = MODULE.doctor(Path(directory) / "missing")
            self.assertFalse(report["provider_authentication_inspected"])
            self.assertFalse(report["credentials_read"])
            self.assertFalse(report["network_access"])


if __name__ == "__main__":
    unittest.main()
