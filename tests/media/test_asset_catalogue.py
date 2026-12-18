#!/usr/bin/env python3
"""Offline tests for the Video Studio asset catalogue. No network or external media."""
import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "packs/media-production/tools/media_asset_catalogue.py"
FIXTURE = ROOT / "tests/media/fixtures/asset-catalogue.json"
ASSET = ROOT / "tests/media/fixtures/assets/synthetic-asset.txt"
spec = importlib.util.spec_from_file_location("media_asset_catalogue", TOOL)
catalogue = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalogue)


class AssetCatalogueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "assets").mkdir()
        (self.root / "assets/synthetic-asset.txt").write_bytes(ASSET.read_bytes())
        self.manifest = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def validate(self, manifest=None):
        return catalogue.validate_catalogue(manifest or self.manifest, self.root)

    def test_valid_local_asset_and_hash(self):
        report = self.validate()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(len(report["verified_assets"]), 1)
        self.assertFalse(report["network_accessed"])
        self.assertFalse(report["files_copied"])
        self.assertFalse(report["assets_executed"])

    def test_unknown_or_restricted_rights_block(self):
        for status in ("unknown", "restricted"):
            manifest = copy.deepcopy(self.manifest)
            manifest["assets"][0]["rights"]["status"] = status
            self.assertEqual(self.validate(manifest)["status"], "blocked")

    def test_commercial_use_must_be_explicit(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["assets"][0]["rights"]["commercial_use"] = False
        self.assertTrue(any("commercial use" in x for x in self.validate(manifest)["blockers"]))

    def test_user_owned_asset_requires_attestation(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["assets"][0]["rights"].pop("owner_attestation")
        self.assertTrue(any("owner_attestation" in x for x in self.validate(manifest)["blockers"]))

    def test_required_consent_must_be_granted_and_referenced(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["assets"][0]["consent"] = {"required": True, "status": "pending"}
        self.assertEqual(self.validate(manifest)["status"], "blocked")
        manifest["assets"][0]["consent"] = {"required": True, "status": "granted"}
        self.assertTrue(any("reference" in x for x in self.validate(manifest)["blockers"]))

    def test_generated_asset_requires_model_provenance(self):
        manifest = copy.deepcopy(self.manifest)
        asset = manifest["assets"][0]
        asset["source"] = {"kind": "generated", "reference": "generation-record"}
        self.assertRaises(catalogue.CatalogueError, self.validate, manifest)
        asset["provenance"] = {"provider": "provider-a", "model": "model-a",
                               "job_reference": "job-1", "terms_reference": "terms-1"}
        self.assertEqual(self.validate(manifest)["status"], "passed")

    def test_hash_mismatch_blocks(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["assets"][0]["sha256"] = "0" * 64
        self.assertTrue(any("sha256 mismatch" in x for x in self.validate(manifest)["blockers"]))

    def test_path_traversal_and_absolute_paths_are_rejected(self):
        for value in ("../outside.txt", "/etc/passwd", "assets/../outside.txt", "assets\\outside.txt", "assets//file.txt"):
            manifest = copy.deepcopy(self.manifest)
            manifest["assets"][0]["path"] = value
            with self.assertRaises(catalogue.CatalogueError, msg=value):
                self.validate(manifest)

    def test_symlink_is_rejected(self):
        outside = self.root / "outside.txt"
        outside.write_text("outside", encoding="utf-8")
        (self.root / "assets/link.txt").symlink_to(outside)
        manifest = copy.deepcopy(self.manifest)
        manifest["assets"][0]["path"] = "assets/link.txt"
        with self.assertRaisesRegex(catalogue.CatalogueError, "symlink"):
            self.validate(manifest)

    def test_duplicate_asset_ids_are_rejected(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["assets"].append(copy.deepcopy(manifest["assets"][0]))
        with self.assertRaisesRegex(catalogue.CatalogueError, "duplicated"):
            self.validate(manifest)

    def test_malformed_types_fail_closed(self):
        for field, value in (("media_type", []), ("sha256", [])):
            manifest = copy.deepcopy(self.manifest)
            manifest["assets"][0][field] = value
            with self.assertRaises(catalogue.CatalogueError):
                self.validate(manifest)


if __name__ == "__main__":
    unittest.main()
