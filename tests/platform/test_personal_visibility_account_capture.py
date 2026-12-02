#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from tools.personal_visibility_accounts import (
    CaptureError,
    build_report,
    capture_account,
    make_inventory,
    main,
    require_private_path,
    require_private_permissions,
    validate_inventory,
    write_private_json,
)

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests/platform/fixtures/social-account-inventory.synthetic.json"
NOW = datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc)


class PersonalVisibilityAccountCaptureTests(unittest.TestCase):
    def test_guided_capture_records_verified_plan_and_entitlement_provenance(self):
        answers = iter([
            "acct_linkedin-primary",
            "linkedin",
            "connected",
            "personal",
            "LinkedIn Premium",
            "paid",
            "verified",
            "account_billing_ui",
            "manual_only", "manual_only", "manual_only", "unknown", "unknown", "manual_only",
            "yes",
            "advanced_audience_insights",
            "available",
            "verified",
            "account_billing_ui",
            "no",
            "5", "4", "4", "3", "4",
            ""
        ])
        account = capture_account(lambda _prompt: next(answers), NOW)
        inventory = make_inventory(account, NOW)
        validate_inventory(inventory)
        self.assertEqual(account["plan"]["tier_label"], "LinkedIn Premium")
        self.assertEqual(account["plan"]["verification_source"], "account_billing_ui")
        self.assertEqual(account["plan"]["verified_at"], NOW.isoformat())
        self.assertEqual(account["entitlements"][0]["verification_state"], "verified")
        self.assertEqual(account["entitlements"][0]["source"], "account_billing_ui")
        self.assertEqual(account["access"]["publish"], "unknown")

    def test_verified_plan_requires_account_ui_evidence(self):
        answers = iter([
            "acct_linkedin-primary", "linkedin", "connected", "personal",
            "LinkedIn Premium", "paid", "verified", "official_documentation"
        ])
        with self.assertRaises(CaptureError):
            capture_account(lambda _prompt: next(answers), NOW)

    def test_verified_entitlement_requires_account_ui_evidence(self):
        answers = iter([
            "acct_linkedin-primary", "linkedin", "connected", "personal",
            "LinkedIn Premium", "paid", "verified", "account_billing_ui",
            "manual_only", "manual_only", "manual_only", "unknown", "unknown", "manual_only",
            "yes", "advanced_audience_insights", "available", "verified", "official_documentation"
        ])
        with self.assertRaises(CaptureError):
            capture_account(lambda _prompt: next(answers), NOW)


    def test_unknown_plan_tier_cannot_be_marked_verified(self):
        answers = iter([
            "acct_linkedin-primary", "linkedin", "connected", "personal",
            "Unknown", "unknown", "verified", "account_billing_ui"
        ])
        with self.assertRaises(CaptureError):
            capture_account(lambda _prompt: next(answers), NOW)

    def test_unknown_entitlement_cannot_be_marked_verified(self):
        answers = iter([
            "acct_linkedin-primary", "linkedin", "connected", "personal",
            "LinkedIn Premium", "paid", "verified", "account_billing_ui",
            "manual_only", "manual_only", "manual_only", "unknown", "unknown", "manual_only",
            "yes", "advanced_audience_insights", "unknown", "verified", "account_billing_ui"
        ])
        with self.assertRaises(CaptureError):
            capture_account(lambda _prompt: next(answers), NOW)

    def test_private_inventory_rejects_personal_identifiers_and_secrets(self):
        with self.assertRaises(CaptureError):
            from tools.personal_visibility_accounts import reject_sensitive
            reject_sensitive({"account_ref": "acct_safe", "notes": "person@example.invalid"})
        with self.assertRaises(CaptureError):
            from tools.personal_visibility_accounts import reject_sensitive
            reject_sensitive({"apiKey": "must-not-be-stored"})
        with self.assertRaises(CaptureError):
            reject_sensitive({"notes": "@private_handle"})
        with self.assertRaises(CaptureError):
            reject_sensitive({"notes": "https://example.invalid/profile"})
        with self.assertRaises(CaptureError):
            reject_sensitive({"notes": "external account 123456789"})

    def test_private_writer_uses_0600_and_refuses_implicit_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "private" / "accounts.json"
            write_private_json(target, {"safe": True})
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            self.assertEqual(target.parent.stat().st_mode & 0o777, 0o700)
            with self.assertRaises(FileExistsError):
                write_private_json(target, {"safe": False})
            write_private_json(target, {"safe": "updated"}, overwrite=True)
            self.assertEqual(json.loads(target.read_text())["safe"], "updated")
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)

    def test_private_paths_cannot_target_public_repository(self):
        with self.assertRaises(CaptureError):
            require_private_path(ROOT / "social-accounts.json")

    def test_inventory_readable_by_others_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.json"
            path.write_text(FIXTURE.read_text())
            path.chmod(0o644)
            with self.assertRaises(CaptureError):
                require_private_permissions(path)
            self.assertEqual(main(["validate", str(path)]), 2)
            path.chmod(0o600)
            require_private_permissions(path)

    def test_synthetic_fixture_is_exempt_from_the_permission_check(self):
        require_private_permissions(FIXTURE)

    def test_private_paths_reject_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "target.json"
            target.write_text("{}")
            link = Path(directory) / "linked.json"
            link.symlink_to(target)
            with self.assertRaises(CaptureError):
                require_private_path(link)

    def test_report_shows_plan_tier_evidence_and_fit_chart(self):
        inventory = json.loads(FIXTURE.read_text(encoding="utf-8"))
        validate_inventory(inventory)
        report = build_report(
            inventory,
            "professional_visibility",
            ["profile_read", "analytics_read"],
            ["advanced_audience_insights"],
            "markdown",
            NOW,
        )
        self.assertIn("Synthetic Premium Example", report)
        self.assertIn("account_billing_ui", report)
        self.assertIn("advanced_audience_insights", report)
        self.assertIn("Account fit score", report)
        self.assertIn("mermaid", report)
        self.assertIn("manual_workflow", report)
        self.assertIn("blocked", report)


    def test_stale_plan_tier_is_downgraded_to_unverified(self):
        inventory = json.loads(FIXTURE.read_text(encoding="utf-8"))
        inventory["accounts"][0]["plan"]["verified_at"] = "2026-10-01T11:00:00Z"
        report = build_report(inventory, "professional_visibility", [], [], "json", NOW)
        data = json.loads(report)
        linkedin = next(item for item in data["account_rankings"] if item["platform"] == "linkedin")
        self.assertEqual(linkedin["plan_tier"]["verification_state"], "unverified")

    def test_stale_premium_entitlement_is_not_available(self):
        from tools.personal_visibility_growth import evaluate_inventory
        inventory = json.loads(FIXTURE.read_text(encoding="utf-8"))
        inventory["accounts"][0]["entitlements"][0]["verified_at"] = "2026-10-01T11:00:00Z"
        result = evaluate_inventory(
            inventory,
            required_capabilities=["profile_read", "analytics_read"],
            required_entitlements=["advanced_audience_insights"],
            now=NOW,
        )
        linkedin = next(item for item in result["account_rankings"] if item["platform"] == "linkedin")
        self.assertEqual(linkedin["eligibility"], "conditional")
        self.assertEqual(linkedin["premium_dependency"], "unknown")
        self.assertEqual(linkedin["verified_entitlements"], [])

    def test_tier_label_is_reported_but_never_changes_fit_score(self):
        inventory = json.loads(FIXTURE.read_text(encoding="utf-8"))
        first = build_report(inventory, "professional_visibility", [], [], "json", NOW)
        changed = json.loads(json.dumps(inventory))
        changed["accounts"][0]["plan"]["tier_label"] = "Free"
        changed["accounts"][0]["plan"]["tier_class"] = "free"
        second = build_report(changed, "professional_visibility", [], [], "json", NOW)
        first_data = json.loads(first)
        second_data = json.loads(second)
        self.assertEqual(first_data["account_rankings"][0]["score"], second_data["account_rankings"][0]["score"])
        self.assertFalse(first_data["scoring_model"]["tier_is_direct_score_factor"])


if __name__ == "__main__":
    unittest.main()
