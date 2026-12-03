#!/usr/bin/env python3
import importlib.util
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('claude_entitlement_preflight', ROOT / 'tools/claude_entitlement_preflight.py')
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)

def fixture():
    return json.loads((ROOT / 'tests/platform/fixtures/claude-account-entitlement.synthetic.json').read_text())

class EntitlementTests(unittest.TestCase):
    def test_synthetic_ultra_snapshot_is_valid_and_eligible(self):
        data = fixture()
        self.assertEqual(MODULE.validate_snapshot(data), [])
        decision, _ = MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(decision, 'eligible')

    def test_non_ultra_plan_requires_review(self):
        data = fixture(); data['plan_tier'] = 'max'
        decision, reasons = MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(decision, 'needs_review')
        self.assertTrue(any('not Ultra' in reason for reason in reasons))

    def test_unverified_ultra_requires_review(self):
        data = fixture(); data['ultra_verification'] = 'temporary_limit'
        decision, _ = MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(decision, 'needs_review')

    def test_api_key_environment_blocks(self):
        data = fixture(); data['local_preflight']['api_key_environment_present'] = True
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'blocked')

    def test_provider_override_blocks(self):
        data = fixture(); data['local_preflight']['provider_override_environment_present'] = True
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'blocked')

    def test_usage_credits_block_payg_fallback(self):
        data = fixture(); data['usage_credits_enabled'] = True
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'blocked')

    def test_unknown_usage_fails_closed(self):
        data = fixture(); data['weekly_usage_percent'] = None
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'needs_review')

    def test_near_limit_requires_review(self):
        data = fixture(); data['weekly_usage_percent'] = 82
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'needs_review')

    def test_pause_threshold(self):
        data = fixture(); data['weekly_usage_percent'] = 96
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'pause')

    def test_stale_snapshot_requires_review(self):
        data = fixture()
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 12, 1, 13, 0, tzinfo=timezone.utc))[0], 'needs_review')

    def test_no_subscription_auth_blocks(self):
        data = fixture(); data['subscription_auth_confirmed'] = False
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'blocked')

    def test_invalid_usage_range_rejected(self):
        data = fixture(); data['weekly_usage_percent'] = 101
        self.assertTrue(MODULE.validate_snapshot(data))

    def test_stale_high_usage_requires_review_not_pause(self):
        data = fixture(); data['weekly_usage_percent'] = 99
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 12, 1, 13, 0, tzinfo=timezone.utc))[0], 'needs_review')

    def test_malformed_snapshot_is_rejected_without_crashing(self):
        self.assertTrue(MODULE.validate_snapshot([]))
        data = fixture(); data['usage_credits_enabled'] = []
        self.assertTrue(MODULE.validate_snapshot(data))

    def test_unknown_credits_requires_review(self):
        data = fixture(); data['usage_credits_enabled'] = 'unknown'
        self.assertEqual(MODULE.evaluate(data, datetime(2026, 11, 29, 12, 30, tzinfo=timezone.utc))[0], 'needs_review')

if __name__ == '__main__':
    unittest.main()
