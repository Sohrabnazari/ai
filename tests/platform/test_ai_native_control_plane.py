#!/usr/bin/env python3
"""Regression tests for the AI Native Control Plane integration map."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import validate_ai_native_control_plane as validator  # noqa: E402


class AiNativeControlPlaneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(
            (ROOT / "registry/ai-native-control-plane-integration.json").read_text(encoding="utf-8")
        )

    def errors(self, registry):
        return validator.validate(copy.deepcopy(registry), ROOT)

    def test_current_integration_map_is_valid(self):
        self.assertEqual([], self.errors(self.registry))

    def test_duplicate_phase_ids_are_rejected(self):
        registry = copy.deepcopy(self.registry)
        registry["delivery_phases"][1]["id"] = "I1"
        self.assertTrue(any("six unique integration phases" in error for error in self.errors(registry)))

    def test_unverified_always_on_memory_cannot_be_marked_complete(self):
        registry = copy.deepcopy(self.registry)
        registry["brain_maturity"][4]["state"] = "available"
        self.assertTrue(any("Always-on memory" in error for error in self.errors(registry)))

    def test_qdrant_cannot_become_a_default_before_evaluation(self):
        registry = copy.deepcopy(self.registry)
        registry["safety_invariants"]["no_qdrant_before_evaluation"] = False
        self.assertTrue(any("no_qdrant_before_evaluation" in error for error in self.errors(registry)))

    def test_graph_database_cannot_become_default_before_evaluation(self):
        registry = copy.deepcopy(self.registry)
        registry["safety_invariants"]["no_graph_db_before_evaluation"] = False
        self.assertTrue(any("no_graph_db_before_evaluation" in error for error in self.errors(registry)))

    def test_task_state_must_have_one_authority(self):
        registry = copy.deepcopy(self.registry)
        registry["safety_invariants"]["single_task_authority"] = False
        self.assertTrue(any("single_task_authority" in error for error in self.errors(registry)))

    def test_merge_and_deploy_remain_human_gated(self):
        registry = copy.deepcopy(self.registry)
        registry["safety_invariants"]["human_merge_and_deploy"] = False
        self.assertTrue(any("human_merge_and_deploy" in error for error in self.errors(registry)))

    def test_workflow_must_include_human_approval(self):
        registry = copy.deepcopy(self.registry)
        registry["idea_to_mvp"] = [
            item for item in registry["idea_to_mvp"] if item["owner"] != "human"
        ]
        self.assertTrue(any("human approval" in error for error in self.errors(registry)))

    def test_authority_references_must_exist(self):
        registry = copy.deepcopy(self.registry)
        registry["authorities"]["brain_architecture"] = "docs/not-a-real-brain.md"
        self.assertTrue(any("does not exist" in error for error in self.errors(registry)))

    def test_mcp_v2_remains_an_existing_authority(self):
        self.assertEqual(
            "docs/claude-code-mcp-v2-readiness.md",
            self.registry["authorities"]["claude_mcp_v2"],
        )

    def test_level_three_and_four_are_architecture_not_runtime_claims(self):
        registry = copy.deepcopy(self.registry)
        registry["brain_maturity"][2]["state"] = "available"
        registry["brain_maturity"][3]["state"] = "available"
        errors = self.errors(registry)
        self.assertTrue(any("Hybrid retrieval" in error for error in errors))
        self.assertTrue(any("Relationship graph" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
