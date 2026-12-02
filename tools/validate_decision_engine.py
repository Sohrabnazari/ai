#!/usr/bin/env python3
"""Offline validator for the AvalAI/JeV decision-engine contract and fixtures."""
from __future__ import annotations
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry/decision-engine-provider-profile.json"
REQUEST = ROOT / "tests/platform/fixtures/jev-systemone-request.example.json"
RESPONSE = ROOT / "tests/platform/fixtures/jev-systemone-response.example.json"
REQUEST_SCHEMA = ROOT / "schemas/jev-systemone-request.schema.json"
RESPONSE_SCHEMA = ROOT / "schemas/jev-systemone-response.schema.json"

class ContractError(ValueError):
    """An invalid decision-engine contract artifact."""

def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ContractError(f"{path.name} must contain an object")
    return value

def finite_range(value: Any, low: float, high: float, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ContractError(f"{label} must be finite")
    if not low <= value <= high:
        raise ContractError(f"{label} outside allowed range")

def validate_request(request: dict[str, Any], registry: dict[str, Any]) -> None:
    if request.get("model") not in {item["id"] for item in registry["models"]}:
        raise ContractError("unregistered model alias")
    if not isinstance(request.get("state"), (str, dict, list)):
        raise ContractError("state must be a string, object, or array")
    questions = request.get("questions")
    if not isinstance(questions, dict) or not questions:
        raise ContractError("questions must be a non-empty object")
    for question_id, question in questions.items():
        if not isinstance(question_id, str) or not question_id or not isinstance(question, dict):
            raise ContractError("invalid question ID or definition")
        if not isinstance(question.get("instructions"), str) or not question["instructions"].strip():
            raise ContractError(f"{question_id}: explicit instructions required")
        kind, criteria = question.get("type"), question.get("criteria")
        if kind == "choice":
            if not isinstance(criteria, dict) or len(criteria) < 2 or any(
                not isinstance(k, str) or not k or not isinstance(v, str) or not v.strip()
                for k, v in criteria.items()
            ):
                raise ContractError(f"{question_id}: choice needs at least two described options")
        elif kind == "score":
            if not isinstance(criteria, list) or not 2 <= len(criteria) <= 10 or any(
                not isinstance(v, str) or not v.strip() for v in criteria
            ):
                raise ContractError(f"{question_id}: score needs 2-10 ordered descriptions")
        elif kind == "noul":
            if criteria is not None and (
                not isinstance(criteria, dict) or set(criteria) - {"true", "false"}
                or any(not isinstance(v, str) or not v.strip() for v in criteria.values())
            ):
                raise ContractError(f"{question_id}: invalid Noul criteria")
        else:
            raise ContractError(f"{question_id}: unsupported primitive")

def validate_response(request: dict[str, Any], response: dict[str, Any], expected_model: str | None = None) -> None:
    model = expected_model or request["model"]
    if response.get("model") != model:
        raise ContractError("response model does not match requested alias")
    answers, questions = response.get("answers"), request["questions"]
    if not isinstance(answers, dict) or set(answers) != set(questions):
        raise ContractError("response must contain exactly the requested answer IDs")
    for qid, question in questions.items():
        answer, kind = answers[qid], question["type"]
        if not isinstance(answer, dict) or answer.get("type") != kind:
            raise ContractError(f"{qid}: answer type mismatch")
        if kind == "choice":
            if answer.get("choice") not in question["criteria"]:
                raise ContractError(f"{qid}: choice is not allowlisted")
            if "confidence" in answer:
                finite_range(answer["confidence"], 0, 1, f"{qid}.confidence")
            probabilities = answer.get("probabilities")
            if probabilities is not None:
                if not isinstance(probabilities, dict) or set(probabilities) - set(question["criteria"]):
                    raise ContractError(f"{qid}: invalid probability keys")
                for key, value in probabilities.items():
                    finite_range(value, 0, 1, f"{qid}.probabilities.{key}")
                # Preserve partial maps: a captured Jev response omitted its selected key.
        elif kind == "score":
            finite_range(answer.get("score"), 0, len(question["criteria"]) - 1, f"{qid}.score")
            if "confidence" in answer:
                finite_range(answer["confidence"], 0, 1, f"{qid}.confidence")
            legend = answer.get("legend")
            if legend is not None and not isinstance(legend, dict):
                raise ContractError(f"{qid}: legend must be an object")
            probabilities = answer.get("probabilities")
            if probabilities is not None:
                if not isinstance(probabilities, dict):
                    raise ContractError(f"{qid}: probabilities must be an object")
                allowed = {str(i) for i in range(len(question["criteria"]))}
                if set(probabilities) - allowed:
                    raise ContractError(f"{qid}: probability position outside rubric")
                for key, value in probabilities.items():
                    finite_range(value, 0, 1, f"{qid}.probabilities.{key}")
        else:
            finite_range(answer.get("noul"), 0, 1, f"{qid}.noul")

def validate_all() -> None:
    registry, request, response = load_json(REGISTRY), load_json(REQUEST), load_json(RESPONSE)
    for path in (REQUEST_SCHEMA, RESPONSE_SCHEMA):
        if load_json(path).get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            raise ContractError(f"{path.name}: unsupported JSON Schema draft")
    if registry.get("provider") != "avalai" or registry.get("endpoint") != "/systemone":
        raise ContractError("registry must identify AvalAI native System One")
    if registry.get("live_api_verified_by_repository") is not False:
        raise ContractError("offline checks must not claim live provider verification")
    if registry.get("fallback_policy") != "disabled":
        raise ContractError("provider/model fallback must remain disabled")
    if registry.get("execution_authority") is not False or registry.get("may_grant_permissions") is not False:
        raise ContractError("decision provider must not gain execution or permission authority")
    if registry.get("default_model") != "jev-latest":
        raise ContractError("unexpected default decision alias")
    validate_request(request, registry)
    validate_response(request, response)
    if "implementation" in response["answers"]["task_class"].get("probabilities", {}):
        raise ContractError("fixture must preserve the sparse probability example")

if __name__ == "__main__":
    validate_all()
    print("PASS: Jev/AvalAI registry, request and response fixtures satisfy the offline contract.")
