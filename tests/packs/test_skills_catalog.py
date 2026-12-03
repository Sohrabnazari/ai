import json, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "packs/agent-skills-catalog/tools/skills_catalog.py"
sys.path.insert(0, str(TOOL.parent))
import skills_catalog as sc  # noqa: E402


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.cat = sc.load()

    def test_catalog_valid(self):
        self.assertEqual(sc.validate(self.cat), [])

    def test_default_plan_excludes_risky_items(self):
        for agent in self.cat["agentTargets"]:
            ids = {s["id"] for s in sc.plan(self.cat, agent)}
            self.assertEqual(ids, {"frontend-design", "mcp-builder"})

    def test_plugins_only_for_claude(self):
        steps = sc.plan(self.cat, "codex", include=["superpowers"])
        self.assertEqual([s for s in steps if s["id"] == "superpowers"], [])
        claude = sc.plan(self.cat, "claude", include=["superpowers"])
        self.assertTrue(any(c.startswith("/plugin install") for s in claude for c in s["commands"]))

    def test_hooked_item_cannot_default_install(self):
        bad = json.loads(json.dumps(self.cat))
        bad["items"][0]["hooks"] = True
        self.assertTrue(sc.validate(bad))

    def test_cli_never_executes(self):
        r = subprocess.run([sys.executable, str(TOOL), "plan", "--agent", "claude"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Nothing is executed", r.stdout)

    def test_unknown_include_fails(self):
        r = subprocess.run([sys.executable, str(TOOL), "plan", "--include", "nope"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
