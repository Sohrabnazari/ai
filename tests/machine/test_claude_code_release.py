#!/usr/bin/env python3
import copy
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("claude_release", ROOT / "tools/validate_claude_code_release.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ClaudeCodeReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = MODULE.load(MODULE.CATALOG)
        cls.schema = MODULE.load(MODULE.SCHEMA)

    def test_catalog_is_valid(self):
        MODULE.validate(self.catalog, self.schema)

    def test_plan_tier_cannot_prove_model_capability(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["account_policy"]["plan_label_is_not_capability_proof"] = False
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_account_rotation_is_forbidden(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["account_policy"]["allow_account_rotation"] = True
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_quota_pooling_is_forbidden(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["account_policy"]["allow_quota_pooling"] = True
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_expired_pro_promotion_is_not_current_allowance(self):
        catalog = copy.deepcopy(self.catalog)
        item = next(x for x in catalog["capabilities"] if x["id"] == "fable_pro_team_standard_promotion")
        item["evidence_state"] = "documented_unverified"
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_cloud_environment_requires_secret_and_domain_controls(self):
        catalog = copy.deepcopy(self.catalog)
        item = next(x for x in catalog["capabilities"] if x["id"] == "cloud_environment_setup")
        item["safety_controls"].remove("never_expose_secret_to_model")
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_storage_cleanup_warns_on_dirty_worktrees(self):
        catalog = copy.deepcopy(self.catalog)
        item = next(x for x in catalog["capabilities"] if x["id"] == "storage_worktree_inventory_and_cleanup")
        item["safety_controls"].remove("warn_uncommitted_changes")
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_ultrathink_is_one_turn_only(self):
        catalog = copy.deepcopy(self.catalog)
        item = next(x for x in catalog["capabilities"] if x["id"] == "one_turn_ultrathink_effort")
        item["safety_controls"].remove("do_not_change_session_default_effort")
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_operator_supplied_source_cannot_be_claimed_verified(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["source"]["verified"] = True
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)

    def test_duplicate_capability_ids_are_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["capabilities"].append(copy.deepcopy(catalog["capabilities"][0]))
        with self.assertRaises(SystemExit):
            MODULE.validate(catalog, self.schema)


if __name__ == "__main__":
    unittest.main()
