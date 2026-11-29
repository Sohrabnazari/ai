from __future__ import annotations

import copy
import json
import os
import stat
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from tools.personal_visibility_v8b import (
    V8BError, build_experiment, create_template, record_manual_read_only_attestation, validate_files,
)

ROOT = Path(__file__).resolve().parents[2]
INVENTORY_PATH = ROOT / "tests/platform/fixtures/social-account-inventory.synthetic.json"
SESSION_PATH = ROOT / "tests/platform/fixtures/social-profile-audit-session.synthetic.json"
NOW = datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc)


class PersonalVisibilityV8BTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))
        cls.session = json.loads(SESSION_PATH.read_text(encoding="utf-8"))

    def plan(self, inventory=None, session=None, **kwargs):
        return build_experiment(
            copy.deepcopy(inventory or self.inventory), copy.deepcopy(session or self.session),
            objective=kwargs.get("objective", "professional_visibility"),
            metric_name=kwargs.get("metric_name", "profile_views"),
            start_date=kwargs.get("start_date", "2026-11-30"),
            target_growth_percent=kwargs.get("target_growth_percent", 10),
            stop_decline_percent=kwargs.get("stop_decline_percent", 20),
            required_capabilities=kwargs.get("required_capabilities"),
            required_entitlements=kwargs.get("required_entitlements", ["advanced_audience_insights"]),
            now=NOW,
        )

    def test_builds_exact_30_day_experiment_with_weekly_checkpoints(self):
        result = self.plan()
        self.assertEqual(result["window"]["duration_days"], 30)
        self.assertEqual(result["window"]["end_date"], "2026-12-29")
        self.assertEqual([item["day"] for item in result["checkpoints"]], [7, 14, 21, 28, 30])
        self.assertEqual(result["primary_metric"]["target_value"], 1320.0)
        self.assertEqual(result["premium_dependency"], "verified_available")
        self.assertEqual(result["plan_tier"]["verification_source"], "account_billing_ui")
        self.assertFalse(result["approval"]["external_writes_allowed"])

    def test_paid_tier_is_not_a_score_factor_when_entitlement_is_verified(self):
        paid = self.plan()
        free_inventory = copy.deepcopy(self.inventory)
        free_inventory["accounts"][0]["plan"]["tier_label"] = "Free"
        free_inventory["accounts"][0]["plan"]["tier_class"] = "free"
        free = self.plan(inventory=free_inventory)
        self.assertEqual(paid["fit_score"], free["fit_score"])
        self.assertEqual(paid["eligibility"], free["eligibility"])
        self.assertEqual(free["premium_dependency"], "verified_available")

    def test_unknown_tier_does_not_block_non_premium_experiment(self):
        inventory = copy.deepcopy(self.inventory)
        inventory["accounts"][0]["plan"]["tier_label"] = "Unknown"
        inventory["accounts"][0]["plan"]["tier_class"] = "unknown"
        inventory["accounts"][0]["plan"]["verification_state"] = "unknown"
        inventory["accounts"][0]["plan"].pop("verification_source", None)
        inventory["accounts"][0]["plan"].pop("verified_at", None)
        result = self.plan(inventory=inventory, required_entitlements=[])
        self.assertEqual(result["premium_dependency"], "none")
        self.assertEqual(result["eligibility"], "eligible")

    def test_stale_required_entitlement_is_not_available(self):
        inventory = copy.deepcopy(self.inventory)
        inventory["accounts"][0]["entitlements"][0]["verified_at"] = "2026-10-01T11:00:00Z"
        with self.assertRaises(V8BError):
            self.plan(inventory=inventory)

    def test_future_dated_entitlement_beyond_clock_skew_is_not_available(self):
        inventory = copy.deepcopy(self.inventory)
        inventory["accounts"][0]["entitlements"][0]["verified_at"] = "2026-11-29T12:36:00Z"
        with self.assertRaises(V8BError):
            self.plan(inventory=inventory)

    def test_paid_plan_without_verified_required_entitlement_is_blocked(self):
        inventory = copy.deepcopy(self.inventory)
        inventory["accounts"][0]["entitlements"][0]["verification_state"] = "unknown"
        with self.assertRaises(V8BError):
            self.plan(inventory=inventory)

    def test_unconnected_account_is_blocked(self):
        inventory = copy.deepcopy(self.inventory)
        inventory["accounts"][0]["connection_state"] = "not_connected"
        with self.assertRaises(V8BError):
            self.plan(inventory=inventory)

    def test_unknown_or_denied_access_is_blocked(self):
        for state in ("unknown", "denied"):
            inventory = copy.deepcopy(self.inventory)
            inventory["accounts"][0]["access"]["analytics_read"] = state
            with self.subTest(state=state), self.assertRaises(V8BError):
                self.plan(inventory=inventory)

    def test_manual_only_account_produces_manual_workflow(self):
        inventory = copy.deepcopy(self.inventory)
        account = inventory["accounts"][0]
        account["connection_state"] = "manual_only"
        account["access"]["profile_read"] = "manual_only"
        account["access"]["analytics_read"] = "manual_only"
        result = self.plan(inventory=inventory)
        self.assertEqual(result["eligibility"], "manual_workflow")
        self.assertEqual(result["execution_mode"], "manual_only")

    def test_manual_read_only_attestation_is_required(self):
        session = copy.deepcopy(self.session)
        session["manual_read_only_attestation"]["confirmed"] = False
        session["manual_read_only_attestation"]["confirmed_at"] = None
        session["manual_read_only_attestation"]["scopes"] = []
        with self.assertRaises(V8BError):
            self.plan(session=session)

    def test_objective_must_be_in_the_audit(self):
        with self.assertRaises(V8BError):
            self.plan(objective="career_opportunities")

    def test_baseline_metric_must_precede_experiment_window(self):
        session = copy.deepcopy(self.session)
        session["audit"]["metrics"][0]["period_end"] = "2026-12-01T00:00:00Z"
        with self.assertRaises(V8BError):
            self.plan(session=session)

    def test_missing_or_zero_metric_is_blocked(self):
        session = copy.deepcopy(self.session)
        session["audit"]["metrics"] = []
        with self.assertRaises(V8BError):
            self.plan(session=session)
        session["audit"]["metrics"] = [{"name": "profile_views", "value": 0, "unit": "views", "source": "manual", "period_start": "2026-11-01T00:00:00Z", "period_end": "2026-11-28T00:00:00Z"}]
        with self.assertRaises(V8BError):
            self.plan(session=session)

    def test_audit_profile_urls_and_account_labels_are_rejected(self):
        for field, value in (("profile_url", "https://example.invalid/private-profile"), ("account_label", "My private LinkedIn account")):
            session = copy.deepcopy(self.session)
            session["audit"][field] = value
            with self.subTest(field=field), self.assertRaises(V8BError):
                self.plan(session=session)

    def test_template_is_private_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audits" / "acct_demo-linkedin.json"
            created = create_template(INVENTORY_PATH, "acct_demo-linkedin", path, NOW)
            self.assertTrue(created.exists())
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(created.stat().st_mode), 0o600)
                self.assertEqual(stat.S_IMODE(created.parent.stat().st_mode), 0o700)
            with self.assertRaises(Exception):
                create_template(INVENTORY_PATH, "acct_demo-linkedin", path, NOW)

    def test_template_rejects_repository_local_output(self):
        path = ROOT / "tests" / "platform" / "fixtures" / "should-not-create-v8b.json"
        with self.assertRaises(Exception):
            create_template(INVENTORY_PATH, "acct_demo-linkedin", path, NOW)
        self.assertFalse(path.exists())

    def test_attestation_requires_explicit_confirmation_and_both_read_scopes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = create_template(INVENTORY_PATH, "acct_demo-linkedin", Path(directory) / "audit.json", NOW)
            with self.assertRaises(V8BError):
                record_manual_read_only_attestation(INVENTORY_PATH, path, False, ["profile_read", "analytics_read"], NOW)
            with self.assertRaises(V8BError):
                record_manual_read_only_attestation(INVENTORY_PATH, path, True, ["profile_read"], NOW)
            result = record_manual_read_only_attestation(INVENTORY_PATH, path, True, ["profile_read", "analytics_read"], NOW)
            self.assertTrue(result["manual_read_only_attestation"]["confirmed"])
            self.assertFalse(result["manual_read_only_attestation"]["external_writes_allowed"])

    def test_synthetic_fixture_validates_as_ready_without_live_account_access(self):
        result = validate_files(INVENTORY_PATH, SESSION_PATH, now=NOW)
        self.assertTrue(result["valid"])
        self.assertEqual(result["readiness"], "eligible")
        self.assertEqual(result["account_ref"], "acct_demo-linkedin")
        self.assertFalse(result["external_writes_allowed"])


if __name__ == "__main__":
    unittest.main()
