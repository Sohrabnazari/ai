from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "personal_visibility_inventory.py"
FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "social-account-inventory.synthetic.json"


class PersonalVisibilityInventoryCliTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(TOOL), *map(str, args)],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_template_is_unknown_by_default_private_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "private" / "accounts.json"
            result = self.run_cli("template", "--output", str(path), "--platform", "linkedin", "--account-ref", "acct_linkedin-primary")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(path.read_text())["accounts"][0]["plan"]["tier_class"], "unknown")
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            before = path.read_bytes()
            duplicate = self.run_cli("template", "--output", str(path))
            self.assertEqual(duplicate.returncode, 2)
            self.assertEqual(path.read_bytes(), before)

    def test_template_refuses_to_write_private_account_data_inside_repository(self):
        path = ROOT / ".personal-visibility-private-inventory-test.json"
        self.assertFalse(path.exists())
        result = self.run_cli("template", "--output", str(path), "--account-ref", "acct_repo-test")
        self.assertEqual(result.returncode, 2)
        self.assertIn("outside the Git repository", result.stderr)
        self.assertFalse(path.exists())

    def test_add_account_preserves_existing_inventory_and_rejects_duplicate_alias(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "accounts.json"
            created = self.run_cli("template", "--output", str(path), "--platform", "linkedin", "--account-ref", "acct_linkedin-primary")
            self.assertEqual(created.returncode, 0, created.stderr)
            added = self.run_cli("add-account", str(path), "--platform", "github", "--account-ref", "acct_github-personal")
            self.assertEqual(added.returncode, 0, added.stderr)
            inventory = json.loads(path.read_text())
            self.assertEqual(len(inventory["accounts"]), 2)
            self.assertEqual(inventory["accounts"][1]["plan"]["verification_state"], "unknown")
            duplicate = self.run_cli("add-account", str(path), "--platform", "github", "--account-ref", "acct_github-personal")
            self.assertEqual(duplicate.returncode, 2)
            self.assertEqual(len(json.loads(path.read_text())["accounts"]), 2)

    def test_validate_rejects_world_readable_private_inventory(self):
        if os.name != "posix":
            self.skipTest("POSIX file permission semantics only")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "accounts.json"
            created = self.run_cli("template", "--output", str(path), "--account-ref", "acct_local-primary")
            self.assertEqual(created.returncode, 0, created.stderr)
            path.chmod(0o644)
            result = self.run_cli("validate", str(path))
            self.assertEqual(result.returncode, 2)
            self.assertIn("not private", result.stderr)

    def test_growth_plan_uses_verified_access_and_does_not_upsell(self):
        result = self.run_cli(
            "plan", str(FIXTURE),
            "--require-capability", "profile_read",
            "--require-capability", "analytics_read",
            "--require-entitlement", "advanced_audience_insights",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        ranked = {item["platform"]: item for item in plan["account_rankings"]}
        self.assertEqual(ranked["linkedin"]["eligibility"], "eligible")
        self.assertEqual(ranked["linkedin"]["premium_dependency"], "verified_available")
        self.assertEqual(ranked["github"]["premium_dependency"], "unavailable")
        self.assertEqual(ranked["x"]["eligibility"], "blocked")
        self.assertFalse(plan["scoring_model"]["tier_is_direct_score_factor"])
        self.assertTrue(plan["safety"]["no_upgrade_assumption"])
        self.assertTrue(plan["safety"]["no_external_writes"])

    def test_report_exposes_only_alias_and_verified_plan_summary(self):
        result = self.run_cli("report", str(FIXTURE))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("acct_demo-linkedin", result.stdout)
        self.assertIn("Synthetic Premium Example", result.stdout)
        self.assertNotIn("synthetic://billing", result.stdout)
        self.assertNotIn("limitations", result.stdout)


if __name__ == "__main__":
    unittest.main()
