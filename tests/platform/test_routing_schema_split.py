"""Guard against three routing schemas collapsing into one filename again."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class RoutingSchemaSplit(unittest.TestCase):
    def test_each_schema_requires_only_its_own_fields(self):
        cost = set(load("schemas/model-routing-policy.schema.json")["required"])
        claude = set(load("schemas/claude-routing-policy.schema.json")["required"])
        provider = set(load("schemas/provider-routing-policy.schema.json")["required"])
        self.assertIn("monthly_budget_usd", cost)
        self.assertIn("authentication", claude)
        self.assertIn("providers", provider)
        self.assertFalse(cost & {"authentication", "providers"})
        self.assertFalse(claude & {"monthly_budget_usd", "providers"})
        self.assertFalse(provider & {"monthly_budget_usd", "authentication"})

    def test_registries_satisfy_their_schema_required_lists(self):
        pairs = [
            ("registry/model-routing-policy.json", "schemas/model-routing-policy.schema.json"),
            ("registry/claude-routing-policy.json", "schemas/claude-routing-policy.schema.json"),
            ("registry/provider-routing.json", "schemas/provider-routing-policy.schema.json"),
        ]
        for reg, sch in pairs:
            with self.subTest(reg=reg):
                missing = set(load(sch)["required"]) - set(load(reg))
                self.assertFalse(missing, missing)

    def test_registry_has_no_camel_case_leftovers(self):
        self.assertNotIn("schemaVersion", load("registry/model-routing-policy.json"))


if __name__ == "__main__":
    unittest.main()
