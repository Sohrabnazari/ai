from __future__ import annotations

import copy
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "tools" / "validate_account_evidence_sources.py"
SPEC = importlib.util.spec_from_file_location("account_evidence_sources", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class AccountEvidenceSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = MODULE.read_json(MODULE.REGISTRY)

    def test_catalog_covers_all_reviewed_providers(self) -> None:
        result = MODULE.validate_catalog(self.catalog)
        self.assertEqual(result["provider_count"], 5)
        self.assertEqual(result["ui_plan_sources"], 5)
        self.assertEqual(result["ui_usage_sources"], 5)

    def test_claude_cli_probe_is_auth_only(self) -> None:
        claude = next(item for item in self.catalog["providers"] if item["provider_id"] == "anthropic")
        probe = claude["machine_readable"]
        self.assertEqual(probe["status"], "documented_auth_only")
        self.assertNotIn("subscription_plan", probe["captures"])
        self.assertNotIn("remaining_quota", probe["captures"])

    def test_other_providers_do_not_claim_undocumented_cli_or_api_probes(self) -> None:
        for provider in self.catalog["providers"]:
            if provider["provider_id"] == "anthropic":
                continue
            self.assertEqual(provider["machine_readable"]["status"], "not_documented")
            self.assertIsNone(provider["machine_readable"]["command"])
            self.assertEqual(provider["machine_readable"]["captures"], [])

    def test_openai_subscription_and_api_billing_are_separate(self) -> None:
        openai = next(item for item in self.catalog["providers"] if item["provider_id"] == "openai")
        self.assertEqual(openai["billing_relationship"], "separate")
        self.assertTrue(any("API platform billing" in item for item in openai["limitations"]))

    def test_x_subscription_and_cursor_third_party_billing_are_not_collapsed(self) -> None:
        xai = next(item for item in self.catalog["providers"] if item["provider_id"] == "xai")
        cursor = next(item for item in self.catalog["providers"] if item["provider_id"] == "cursor")
        self.assertEqual(xai["billing_relationship"], "mixed")
        self.assertEqual(cursor["billing_relationship"], "mixed")
        self.assertTrue(any("shared weekly" in item for item in cursor["limitations"]))
        self.assertTrue(any("Third-party models" in item for item in cursor["limitations"]))

    def test_duplicate_provider_is_rejected(self) -> None:
        changed = copy.deepcopy(self.catalog)
        changed["providers"].append(copy.deepcopy(changed["providers"][0]))
        with self.assertRaises(MODULE.CatalogError):
            MODULE.validate_catalog(changed)

    def test_non_official_source_url_is_rejected(self) -> None:
        changed = copy.deepcopy(self.catalog)
        changed["providers"][0]["plan_source"]["urls"][0] = "https://example.com/account"
        with self.assertRaises(MODULE.CatalogError):
            MODULE.validate_catalog(changed)

    def test_auth_probe_cannot_claim_plan_or_quota(self) -> None:
        changed = copy.deepcopy(self.catalog)
        claude = next(item for item in changed["providers"] if item["provider_id"] == "anthropic")
        claude["machine_readable"]["captures"].append("remaining_quota")
        with self.assertRaises(MODULE.CatalogError):
            MODULE.validate_catalog(changed)

    def test_private_account_fields_are_rejected(self) -> None:
        changed = copy.deepcopy(self.catalog)
        changed["providers"][0]["account_id"] = "real-account-id"
        with self.assertRaises(MODULE.CatalogError):
            MODULE.validate_catalog(changed)

    def test_plan_and_usage_sources_are_distinct(self) -> None:
        for provider in self.catalog["providers"]:
            self.assertIsNot(provider["plan_source"], provider["usage_source"])
            self.assertNotEqual(provider["plan_source"]["surface"], provider["usage_source"]["surface"])


if __name__ == "__main__":
    unittest.main()
