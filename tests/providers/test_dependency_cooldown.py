import json, unittest
from pathlib import Path

FRAGMENT = Path(__file__).resolve().parents[2] / "providers/claude/settings/dependency-cooldown.settings.json"


class DependencyCooldownTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FRAGMENT.read_text())

    def test_seven_day_window_in_each_package_manager_unit(self):
        env = self.data["env"]
        self.assertEqual(env["npm_config_min_release_age"], "7")
        self.assertEqual(int(env["pnpm_config_minimum_release_age"]), 7 * 24 * 60)
        self.assertEqual(env["UV_EXCLUDE_NEWER"], "7 days")

    def test_overrides_ask_first_and_nothing_is_allowed_or_denied(self):
        perms = self.data["permissions"]
        self.assertEqual(set(perms), {"ask"})
        joined = " ".join(perms["ask"])
        for needle in ("min-release-age", "min_release_age", "minimum-release-age", "UV_EXCLUDE_NEWER", "--exclude-newer"):
            self.assertIn(needle, joined)


if __name__ == "__main__":
    unittest.main()
