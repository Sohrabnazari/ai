#!/usr/bin/env python3
"""Validate project templates against packs and action tags, using only the standard library."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class ProjectTemplateCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.templates = load("registry/project-templates.json")["templates"]
        cls.packs = set(load("registry/packs.json"))
        cls.tags = {tag["id"]: tag for tag in load("registry/action-tags.json")["tags"]}
        cls.schema = load("schemas/project-template.schema.json")
        cls.allowed = set(cls.schema["properties"]["templates"]["items"]["properties"])

    def test_fields_match_schema(self):
        for item in self.templates:
            self.assertLessEqual(set(item), self.allowed, item["id"])

    def test_tag_ids_exist(self):
        for item in self.templates:
            for tag in item.get("tags", []):
                self.assertIn(tag, self.tags, f"{item['id']}: unknown tag {tag}")

    def test_available_templates_reference_known_packs(self):
        for item in self.templates:
            if item["id"] == "generic" or item["status"] != "available":
                continue
            self.assertTrue(item["packs"], f"{item['id']}: available template needs packs")
            self.assertTrue(set(item["packs"]) <= self.packs, f"{item['id']}: unknown pack")

    def test_available_template_covers_its_tag_packs(self):
        for item in self.templates:
            if item["status"] != "available":
                continue
            for tag in item.get("tags", []):
                self.assertEqual(self.tags[tag]["status"], "available", f"{item['id']}: tag {tag}")
                self.assertTrue(set(self.tags[tag]["packs"]) <= set(item["packs"]), f"{item['id']}: tag {tag} packs not covered")

    def test_planned_templates_state_a_reason(self):
        for item in self.templates:
            if item["status"] == "planned":
                self.assertTrue(item.get("notes"), f"{item['id']}: planned template needs a reason in notes")

    def test_available_pack_sets_install(self):
        for item in self.templates:
            if item["status"] != "available" or not item["packs"]:
                continue
            with tempfile.TemporaryDirectory() as target:
                result = subprocess.run([sys.executable, str(ROOT / "installer/manage.py"), "plan", target, *item["packs"]], cwd=ROOT, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, f"{item['id']}: {result.stderr}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
