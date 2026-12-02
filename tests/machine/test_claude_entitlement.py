from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from tools import claude_entitlement as entitlement


def snapshot(plan="unknown", status="unknown", cli=False, source="unknown"):
    assessment = entitlement.assessment(plan, status, cli, source)
    return {
        "schema_version": "1.0.0",
        "snapshot_id": "test-snapshot",
        "observed_at": "2026-11-29T10:00:00Z",
        "provider": "claude-code",
        "plan_tier": plan,
        "plan_source": source,
        "subscription_status": status,
        "cli": {"available": cli, "version": "2.1.0" if cli else None},
        "assessment": assessment,
        "execution": {
            "mode": "supervised" if assessment == "eligible" else "needs_human",
            "max_concurrent_sessions": 1,
            "model_capabilities_verified": False,
            "api_fallback_allowed": False,
            "external_provider_fallback_allowed": False
        },
        "usage": {"state": "unknown", "source": "unknown", "confidence": "unknown"},
        "privacy": {"account_identifiers_saved": False, "credentials_saved": False, "raw_usage_saved": False}
    }


class EntitlementTests(unittest.TestCase):
    def test_unknown_account_defaults_to_human_review(self):
        data = snapshot()
        result = entitlement.validate(data)
        self.assertEqual(result["assessment"], "unknown")
        self.assertEqual(result["max_concurrent_sessions"], 1)

    def test_active_max_plan_and_cli_is_eligible_but_still_single_session(self):
        data = snapshot("max", "active", True, "operator_attested")
        result = entitlement.validate(data)
        self.assertEqual(result["assessment"], "eligible")
        self.assertEqual(result["max_concurrent_sessions"], 1)
        self.assertEqual(data["usage"]["state"], "unknown")

    def test_free_or_inactive_plan_is_blocked(self):
        self.assertEqual(entitlement.validate(snapshot("free", "active", True, "operator_attested"))["assessment"], "blocked")
        self.assertEqual(entitlement.validate(snapshot("max", "inactive", True, "operator_attested"))["assessment"], "blocked")

    def test_unattested_plan_does_not_unlock_execution(self):\n        data = snapshot("max", "active", True, "unknown")\n        self.assertEqual(entitlement.validate(data)["assessment"], "unknown")\n\n    def test_plan_alone_does_not_prove_cli_or_usage(self):
        data = snapshot("max", "active", False, "operator_attested")
        self.assertEqual(entitlement.validate(data)["assessment"], "unknown")
        self.assertEqual(data["usage"]["confidence"], "unknown")

    def test_cannot_raise_concurrency_or_enable_fallback(self):
        data = snapshot("max", "active", True, "operator_attested")
        data["execution"]["max_concurrent_sessions"] = 2
        with self.assertRaisesRegex(entitlement.EntitlementError, "conservative"):
            entitlement.validate(data)

    def test_private_account_identifiers_are_rejected(self):
        data = snapshot()
        data["account_id"] = "private"
        with self.assertRaisesRegex(entitlement.EntitlementError, "fields"):
            entitlement.validate(data)

    def test_example_fixture_is_valid(self):
        root = Path(__file__).resolve().parents[2]
        fixture = json.loads((root / "registry/claude-account-entitlement.example.json").read_text())
        self.assertEqual(entitlement.validate(fixture)["assessment"], "unknown")


if __name__ == "__main__":
    unittest.main()
