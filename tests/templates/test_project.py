#!/usr/bin/env python3
"""Tests for the project template catalog and bootstrap CLI."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "installer" / "project.py"


class ProjectTemplateTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), *map(str, args)], cwd=ROOT, text=True, capture_output=True)

    def test_catalog_has_unique_ids_and_valid_states(self):
        catalog = json.loads((ROOT / "registry/project-templates.json").read_text())
        ids = [item["id"] for item in catalog["templates"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(item["status"] in {"available", "planned"} for item in catalog["templates"]))
        self.assertTrue({"generic", "frontend", "frontend-review", "backend", "fullstack", "monorepo", "microservices", "ai-native-production"} <= set(ids))
        schema = json.loads((ROOT / "schemas/project-template.schema.json").read_text())
        self.assertEqual(schema["properties"]["schema_version"]["const"], catalog["schema_version"])
        pack_ids = set(json.loads((ROOT / "registry/packs.json").read_text()))
        for item in catalog["templates"]:
            self.assertTrue(set(item["packs"]) <= pack_ids, item["id"])
            self.assertTrue(set(item["providers"]) <= {"claude", "codex", "cursor", "gemini", "grok"}, item["id"])
            self.assertTrue(item["roles"])
            self.assertTrue(item["workflows"])

    def test_list_shows_available_and_planned_templates(self):
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("frontend", result.stdout)
        self.assertIn("planned", result.stdout)

    def test_inspect_returns_template_contract(self):
        result = self.run_cli("inspect", "frontend")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["packs"], ["frontend"])

    def test_plan_is_read_only_and_detects_nx_and_pnpm(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            (target / "nx.json").write_text("{}")
            (target / "pnpm-workspace.yaml").write_text("packages: []\n")
            result = self.run_cli("plan", target, "generic")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("nx", result.stdout)
            self.assertIn("pnpm-workspace", result.stdout)
            self.assertFalse((target / ".ai").exists())

    def test_frontend_plan_delegates_to_safe_pack_manager(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli("plan", directory, "frontend-review")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Resolved packs: frontend -> review-loop", result.stdout)
            self.assertIn(".ai/vendor/packs/frontend/", result.stdout)
            self.assertFalse((Path(directory) / ".ai").exists())

    def test_generator_refuses_template_repository_as_target(self):
        result = self.run_cli("apply", ROOT, "generic")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Refusing to install into this template repository", result.stderr)

    def test_apply_creates_manifest_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            result = self.run_cli("apply", target, "generic")
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = target / ".ai/project.json"
            self.assertTrue(manifest.is_file())
            data = json.loads(manifest.read_text())
            self.assertEqual(data["template"]["id"], "generic")
            second = self.run_cli("apply", target, "generic")
            self.assertEqual(second.returncode, 2)
            self.assertIn("refusing to overwrite", second.stderr.lower())

    def test_apply_refuses_symlinked_ai_directory(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as external:
            target = Path(directory)
            (target / ".ai").symlink_to(external, target_is_directory=True)
            result = self.run_cli("apply", target, "generic")
            self.assertEqual(result.returncode, 2)
            self.assertIn("symlinked .ai directory", result.stderr)
            self.assertFalse((Path(external) / "project.json").exists())

    def test_planned_template_cannot_be_installed(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli("apply", directory, "backend")
            self.assertEqual(result.returncode, 2)
            self.assertIn("planned, not installable", result.stderr)


if __name__ == "__main__":
    unittest.main()
