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

    def test_mods_never_default_and_warn(self):
        for agent in self.cat["agentTargets"]:
            self.assertFalse([s for s in sc.plan(self.cat, agent) if "mod" in s["id"]])
        steps = sc.plan(self.cat, "claude", include=["human-gate"])
        cmd = [c for s in steps if s["id"] == "human-gate" for c in s["commands"]][0]
        self.assertIn("unpinned", cmd)
        self.assertEqual([s for s in sc.plan(self.cat, "codex", include=["human-gate"]) if s["id"] == "human-gate"], [])

    def test_mod_install_decision_rejected(self):
        bad = json.loads(json.dumps(self.cat))
        next(i for i in bad["items"] if i["id"] == "human-gate")["decision"] = "install"
        self.assertTrue(sc.validate(bad))

    def test_only_two_skills_install_by_default(self):
        self.assertEqual([i["id"] for i in self.cat["items"] if i["decision"] == "install"], ["frontend-design", "mcp-builder"])

    def test_conflict_marketplaces_need_explicit_include(self):
        ids = {s["id"] for s in sc.plan(self.cat, "claude")}
        self.assertFalse(ids & {"agentsys", "claude-forge", "ccplugins-awesome-claude-code-plugins"})
        steps = sc.plan(self.cat, "claude", include=["agentsys"])
        self.assertTrue(any("marketplace add agent-sh/agentsys" in c for s in steps for c in s["commands"]))

    def test_cli_never_executes(self):
        r = subprocess.run([sys.executable, str(TOOL), "plan", "--agent", "claude"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Nothing is executed", r.stdout)

    def test_unknown_include_fails(self):
        r = subprocess.run([sys.executable, str(TOOL), "plan", "--include", "nope"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
