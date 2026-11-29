from __future__ import annotations
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from provider_account_inventory import account_report, validate_inventory  # noqa: E402
FIXTURE = json.loads((ROOT / "registry" / "provider-account-inventory.example.json").read_text(encoding="utf-8"))

class ProviderAccountInventoryTests(unittest.TestCase):
    def test_synthetic_inventory_is_valid(self) -> None:
        validate_inventory(copy.deepcopy(FIXTURE))
    def test_rejects_raw_account_identity(self) -> None:
        value = copy.deepcopy(FIXTURE)
        value["accounts"][0]["email"] = "private@example.invalid"
        with self.assertRaisesRegex(ValueError, "sensitive field"):
            validate_inventory(value)
    def test_rejects_unverified_premium_tier(self) -> None:
        value = copy.deepcopy(FIXTURE)
        value["accounts"][2]["plan"]["tier_id"] = "max"
        with self.assertRaisesRegex(ValueError, "non-unknown evidence"):
            validate_inventory(value)
    def test_provider_cli_can_observe_auth_without_claiming_plan_or_routing(self) -> None:
        value = copy.deepcopy(FIXTURE)
        value["accounts"].append({
            "account_ref": "acct_codex-cli",
            "provider_id": "openai",
            "client_id": "codex",
            "auth_state": "connected",
            "auth_evidence": {"level": "observed", "source": "provider_cli", "verified_at": "2026-11-29T17:00:00Z"},
            "plan": {"billing_mode": "unknown", "tier_id": "unknown", "tier_label": "unknown",
                     "evidence": {"level": "unknown", "source": "unknown", "verified_at": None}},
            "capabilities": [],
            "usage": {"state": "unknown", "confidence": "unknown", "source": "unknown", "observed_at": None},
            "notes": "Codex CLI authentication observed; plan, capabilities, and usage remain unknown."
        })
        validate_inventory(value)
        codex = next(item for item in account_report(value)["accounts"] if item["client_id"] == "codex")
        self.assertFalse(codex["routing_ready"])
        self.assertEqual(codex["tier_id"], "unknown")

    def test_rejects_connected_auth_without_verified_or_cli_evidence(self) -> None:
        value = copy.deepcopy(FIXTURE)
        value["accounts"][0]["auth_evidence"] = {
            "level": "observed", "source": "manual_entry", "verified_at": "2026-11-29T17:00:00Z"
        }
        with self.assertRaisesRegex(ValueError, "provider CLI observation"):
            validate_inventory(value)

    def test_rejects_authoritative_usage_from_cli(self) -> None:
        value = copy.deepcopy(FIXTURE)
        usage = value["accounts"][0]["usage"]
        usage.update({"state": "available", "confidence": "authoritative", "source": "provider_cli", "observed_at": "2026-11-29T11:00:00Z", "remaining_percent": 90})
        with self.assertRaisesRegex(ValueError, "official account source"):
            validate_inventory(value)
    def test_rejects_quota_account_rotation(self) -> None:
        value = copy.deepcopy(FIXTURE)
        value["policy"]["allow_account_rotation_for_quota"] = True
        with self.assertRaisesRegex(ValueError, "prohibit account rotation"):
            validate_inventory(value)
    def test_rejects_unknown_usage_with_remaining_value(self) -> None:
        value = copy.deepcopy(FIXTURE)
        value["accounts"][0]["usage"]["remaining_percent"] = 80
        with self.assertRaisesRegex(ValueError, "unknown usage"):
            validate_inventory(value)
    def test_template_is_private_and_never_overwrites(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "private" / "inventory.json"
            command = [sys.executable, str(ROOT / "tools" / "provider_account_inventory.py"), "template", "--output", str(target)]
            subprocess.run(command, check=True, capture_output=True, text=True)
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            original = target.read_text(encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(target.read_text(encoding="utf-8"), original)

if __name__ == "__main__":
    unittest.main()
