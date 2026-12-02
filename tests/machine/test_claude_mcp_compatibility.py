#!/usr/bin/env python3
"""Regression tests for the Claude Code MCP v2 compatibility contract."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import validate_claude_mcp_compatibility as validator  # noqa: E402


class ClaudeMcpCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads((ROOT / "registry/claude-mcp-compatibility.json").read_text())
        cls.config = json.loads((ROOT / "skills/frontend-workflow/template/mcp.json").read_text())

    def test_current_registry_matches_existing_template(self):
        self.assertEqual([], validator.validate(copy.deepcopy(self.registry), copy.deepcopy(self.config)))

    def test_global_legacy_override_is_rejected(self):
        registry = copy.deepcopy(self.registry)
        registry["legacy_overrides"]["global_legacy_override_enabled"] = True
        self.assertTrue(any("Global legacy" in error for error in validator.validate(registry, self.config)))

    def test_skills_over_mcp_cannot_be_claimed_on_2_1_321(self):
        registry = copy.deepcopy(self.registry)
        feature = next(item for item in registry["features"] if item["id"] == "skills_over_mcp")
        feature["status"] = "supported_by_runtime"
        self.assertTrue(any("Skills over MCP" in error for error in validator.validate(registry, self.config)))

    def test_mcp_apps_support_must_remain_unverified_for_cli(self):
        registry = copy.deepcopy(self.registry)
        feature = next(item for item in registry["features"] if item["id"] == "mcp_apps_in_claude_code")
        feature["status"] = "supported_by_runtime"
        self.assertTrue(any("MCP Apps support" in error for error in validator.validate(registry, self.config)))

    def test_channels_cannot_be_marked_supported_on_new_revision(self):
        registry = copy.deepcopy(self.registry)
        feature = next(item for item in registry["features"] if item["id"] == "channels_on_new_protocol_revision")
        feature["status"] = "supported_by_runtime"
        self.assertTrue(any("MCP channels" in error for error in validator.validate(registry, self.config)))

    def test_server_inventory_must_match_template(self):
        registry = copy.deepcopy(self.registry)
        registry["configured_servers"].pop()
        self.assertTrue(any("inventory" in error for error in validator.validate(registry, self.config)))

    def test_secret_like_env_names_are_rejected(self):
        config = copy.deepcopy(self.config)
        config["mcpServers"]["next-devtools"]["env"]["NEXT_API_KEY"] = "do-not-commit"
        self.assertTrue(any("secret-like" in error for error in validator.validate(self.registry, config)))

    def test_runtime_protocol_must_not_be_inferred_from_static_config(self):
        registry = copy.deepcopy(self.registry)
        registry["configured_servers"][0]["protocol_revision_observed"] = "2026-07-28"
        self.assertTrue(any("protocol cannot be runtime-verified" in error for error in validator.validate(registry, self.config)))

    def test_tasks_are_conditional_not_guaranteed_by_cli_version(self):
        registry = copy.deepcopy(self.registry)
        feature = next(item for item in registry["features"] if item["id"] == "server_side_tasks_extension")
        feature["status"] = "supported_by_runtime"
        self.assertTrue(any("Tasks must remain conditional" in error for error in validator.validate(registry, self.config)))

    def test_transport_policy_prefers_streamable_http_without_rewriting_stdio(self):
        registry = copy.deepcopy(self.registry)
        registry["transport_policy"]["remote_preferred"] = "sse"
        self.assertTrue(any("Transport policy" in error for error in validator.validate(registry, self.config)))


if __name__ == "__main__":
    unittest.main()
