#!/usr/bin/env python3
"""Regression tests for AvalAI/JeV decision-engine contracts."""
from __future__ import annotations
import copy
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.validate_decision_engine import ContractError, load_json, validate_request, validate_response
REGISTRY = load_json(ROOT / "registry/decision-engine-provider-profile.json")
REQUEST = load_json(ROOT / "tests/platform/fixtures/jev-systemone-request.example.json")
RESPONSE = load_json(ROOT / "tests/platform/fixtures/jev-systemone-response.example.json")

class DecisionEngineContractTests(unittest.TestCase):
    def test_valid_request_and_typed_response(self):
        validate_request(REQUEST, REGISTRY)
        validate_response(REQUEST, RESPONSE)
    def test_unregistered_model_rejected(self):
        request = copy.deepcopy(REQUEST); request["model"] = "unknown"
        with self.assertRaises(ContractError): validate_request(request, REGISTRY)
    def test_unknown_choice_rejected(self):
        response = copy.deepcopy(RESPONSE); response["answers"]["task_class"]["choice"] = "deploy"
        with self.assertRaises(ContractError): validate_response(REQUEST, response)
    def test_missing_answer_rejected(self):
        response = copy.deepcopy(RESPONSE); del response["answers"]["risk"]
        with self.assertRaises(ContractError): validate_response(REQUEST, response)
    def test_wrong_primitive_rejected(self):
        response = copy.deepcopy(RESPONSE); response["answers"]["risk"]["type"] = "noul"
        with self.assertRaises(ContractError): validate_response(REQUEST, response)
    def test_sparse_choice_probabilities_preserved(self):
        self.assertNotIn("implementation", RESPONSE["answers"]["task_class"]["probabilities"])
        validate_response(REQUEST, RESPONSE)
    def test_score_outside_rubric_rejected(self):
        response = copy.deepcopy(RESPONSE); response["answers"]["complexity"]["score"] = 4.0
        with self.assertRaises(ContractError): validate_response(REQUEST, response)
    def test_non_finite_noul_rejected(self):
        response = copy.deepcopy(RESPONSE); response["answers"]["evidence_sufficient"]["noul"] = float("nan")
        with self.assertRaises(ContractError): validate_response(REQUEST, response)
    def test_response_for_different_alias_rejected(self):
        with self.assertRaises(ContractError): validate_response(REQUEST, RESPONSE, expected_model="jev-preview")

if __name__ == "__main__":
    unittest.main()
