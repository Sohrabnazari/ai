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
        projection_catalog = json.loads((ROOT / "registry/provider-projections.json").read_text())
        projection_schema = json.loads((ROOT / "schemas/provider-projection.schema.json").read_text())
        self.assertEqual(projection_schema["properties"]["schema_version"]["const"], projection_catalog["schema_version"])
        self.assertEqual(set(projection_catalog["providers"]), {"claude", "codex", "cursor", "gemini", "grok"})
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
            self.assertFalse((target / "AGENTS.md").exists())
            self.assertIn("AGENTS.md", result.stdout)
            self.assertIn(".cursor/rules/agents-md.mdc", result.stdout)
            self.assertIn(".gemini/settings.json", result.stdout)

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
            self.assertEqual(set(data["providers"]), {"claude", "codex", "cursor", "gemini", "grok"})
            self.assertEqual(data["providerProjection"]["registryVersion"], "1.0.0")
            self.assertTrue((target / "AGENTS.md").is_file())
            self.assertTrue((target / "CLAUDE.md").is_file())
            self.assertTrue((target / ".cursor/rules/agents-md.mdc").is_file())
            self.assertTrue((target / "GEMINI.md").is_file())
            self.assertTrue((target / ".gemini/settings.json").is_file())
            self.assertTrue((target / ".grok/rules/agents-md.md").is_file())
            second = self.run_cli("apply", target, "generic")
            self.assertEqual(second.returncode, 2)
            self.assertIn("refusing to overwrite", second.stderr.lower())

    def test_provider_projection_preserves_existing_files_and_merges_gemini_json(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            (target / "AGENTS.md").write_text("Project-owned instructions\\n")
            (target / ".gemini").mkdir()
            settings = target / ".gemini/settings.json"
            settings.write_text(json.dumps({"theme": "dark", "context": {"fileName": ["CUSTOM.md"]}}))
            result = self.run_cli("apply", target, "generic", "--provider", "gemini")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((target / "AGENTS.md").read_text(), "Project-owned instructions\\n")
            self.assertFalse((target / "CLAUDE.md").exists())
            self.assertTrue((target / "GEMINI.md").is_file())
            merged = json.loads(settings.read_text())
            self.assertEqual(merged["theme"], "dark")
            self.assertEqual(merged["context"]["fileName"], ["CUSTOM.md", "AGENTS.md", "GEMINI.md"])

    def test_provider_projection_refuses_malformed_existing_gemini_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            (target / ".gemini").mkdir()
            (target / ".gemini/settings.json").write_text("{invalid")
            result = self.run_cli("plan", target, "generic", "--provider", "gemini")
            self.assertEqual(result.returncode, 2)
            self.assertIn("Cannot safely merge JSON projection", result.stderr)
            self.assertFalse((target / "AGENTS.md").exists())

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
            result = self.run_cli("apply", directory, "monorepo")
            self.assertEqual(result.returncode, 2)
            self.assertIn("planned, not installable", result.stderr)


if __name__ == "__main__":
    unittest.main()
