#!/usr/bin/env python3
"""Validate import-candidate Dify DSL and exercise deterministic workflow code."""
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "registry/dify-workflows.json"


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:
        fail(f"{path.relative_to(ROOT)}: invalid JSON: {error}")


def execute_workflow(workflow, supplied):
    graph = workflow["workflow"]["graph"]
    start = next(node for node in graph["nodes"] if node["data"]["type"] == "start")
    code = next(node for node in graph["nodes"] if node["data"]["type"] == "code")
    start_names = {item["variable"] for item in start["data"]["variables"]}
    if set(supplied) != start_names:
        fail(f"{workflow['app']['name']}: fixture inputs do not match Start variables")
    namespace = {}
    try:
        exec(compile(code["data"]["code"], workflow["app"]["name"], "exec"), namespace)
        args = {}
        for item in code["data"]["variables"]:
            source = item["value_selector"]
            if source[0] != start["id"] or source[1] not in supplied:
                fail(f"{workflow['app']['name']}: invalid Code input selector {source}")
            args[item["variable"]] = supplied[source[1]]
        result = namespace["main"](**args)
    except SystemExit:
        raise
    except Exception as error:
        fail(f"{workflow['app']['name']}: execution failed: {error}")
    if not isinstance(result, dict) or not isinstance(result.get("result_json"), str):
        fail(f"{workflow['app']['name']}: Code node must return result_json string")
    try:
        return json.loads(result["result_json"])
    except Exception as error:
        fail(f"{workflow['app']['name']}: result_json is invalid JSON: {error}")


def validate_workflow(entry):
    path = ROOT / entry["path"]
    workflow = read_json(path)
    if workflow.get("kind") != "app" or workflow.get("version") != "0.7.0":
        fail(f"{entry['id']}: expected Dify App DSL version 0.7.0")
    if workflow.get("app", {}).get("mode") != "workflow":
        fail(f"{entry['id']}: app mode must be workflow")
    if workflow.get("dependencies") != []:
        fail(f"{entry['id']}: prototype must not require plugins")
    graph = workflow.get("workflow", {}).get("graph", {})
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    ids = [node.get("id") for node in nodes]
    if len(ids) != len(set(ids)):
        fail(f"{entry['id']}: duplicate node IDs")
    by_id = {node["id"]: node for node in nodes}
    if {node.get("data", {}).get("type") for node in nodes} != {"start", "code", "end"}:
        fail(f"{entry['id']}: only Start, Code, and End nodes are permitted")
    if len(nodes) != 3 or len(edges) != 2:
        fail(f"{entry['id']}: expected one linear Start -> Code -> End graph")
    start = next(node for node in nodes if node["data"]["type"] == "start")
    code = next(node for node in nodes if node["data"]["type"] == "code")
    end = next(node for node in nodes if node["data"]["type"] == "end")
    if start["id"] != "start" or code["id"] != "process" or end["id"] != "end":
        fail(f"{entry['id']}: unexpected node identifiers")
    if code["data"].get("code_language") != "python3":
        fail(f"{entry['id']}: Code node must use Python 3")
    if set(code["data"].get("outputs", {})) != {"result_json"}:
        fail(f"{entry['id']}: Code node must expose only result_json")
    if end["data"].get("outputs") != [{
        "value_selector": ["process", "result_json"],
        "value_type": "string",
        "variable": "result_json"
    }]:
        fail(f"{entry['id']}: End output must expose process.result_json")
    for edge in edges:
        if edge.get("source") not in by_id or edge.get("target") not in by_id:
            fail(f"{entry['id']}: edge references an unknown node")
    pairs = {(edge["source"], edge["target"]) for edge in edges}
    if pairs != {("start", "process"), ("process", "end")}:
        fail(f"{entry['id']}: graph is not a linear Start -> Code -> End flow")
    start_variables = {item["variable"] for item in start["data"]["variables"]}
    code_variables = {item["variable"] for item in code["data"]["variables"]}
    if code_variables != start_variables:
        fail(f"{entry['id']}: every input must be explicitly wired to the Code node")
    for item in code["data"]["variables"]:
        if item.get("value_selector") != ["start", item["variable"]]:
            fail(f"{entry['id']}: invalid variable selector for {item['variable']}")
    try:
        parsed = ast.parse(code["data"]["code"])
    except SyntaxError as error:
        fail(f"{entry['id']}: invalid Python Code node: {error}")
    for node in ast.walk(parsed):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [alias.name.split(".")[0] for alias in node.names] if isinstance(node, ast.Import) else [node.module.split(".")[0]]
            if names != ["json"]:
                fail(f"{entry['id']}: only the standard-library json import is allowed")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec", "compile", "__import__", "open"}:
            fail(f"{entry['id']}: unsafe dynamic/file operation in Code node")
    if "model" in code["data"] or "authorization" in code["data"]:
        fail(f"{entry['id']}: no model credentials or external authorization belong in prototypes")
    if not path.is_file():
        fail(f"{entry['id']}: missing DSL file")
    return workflow


def run_cases(workflows):
    by_id = {entry["id"]: workflows[entry["id"]] for entry in workflows}
    route = by_id["route-engineering-task"]
    result = execute_workflow(route, {
        "task_id": "T-1", "domain": "documentation", "risk": "low",
        "context_size": "small", "requires_repo_tools": "false",
        "max_budget_usd": 1.0, "allowed_aliases_json": '["fast","balanced","reasoning"]'
    })
    assert result["recommended_alias"] == "fast" and result["status"] == "recommended"
    result = execute_workflow(route, {
        "task_id": "T-2", "domain": "security", "risk": "high",
        "context_size": "small", "requires_repo_tools": "true",
        "max_budget_usd": 2.0, "allowed_aliases_json": '["fast"]'
    })
    assert result["status"] == "blocked_no_safe_route" and result["recommended_alias"] is None
    result = execute_workflow(route, {
        "task_id": "T-3", "domain": "frontend", "risk": "medium",
        "context_size": "medium", "requires_repo_tools": "true",
        "max_budget_usd": 3.0, "allowed_aliases_json": '["fast"]'
    })
    assert result["recommended_alias"] == "fast"
    result = execute_workflow(route, {
        "task_id": "T-4", "domain": "frontend", "risk": "low",
        "context_size": "small", "requires_repo_tools": "false",
        "max_budget_usd": 1.0, "allowed_aliases_json": '["root"]'
    })
    assert result["status"] == "invalid_policy"
    result = execute_workflow(route, {
        "task_id": "T-5", "domain": "security", "risk": "high",
        "context_size": "small", "requires_repo_tools": "true",
        "max_budget_usd": 4.0, "allowed_aliases_json": '["reasoning"]'
    })
    assert result["recommended_alias"] == "reasoning" and result["requires_human_approval"] is True

    review = by_id["review-pull-request"]
    base_review = {
        "project_id": "demo", "pr_number": 12, "diff_artifact_ref": "artifact://diff/12",
        "changed_files_json": '["src/app.ts"]', "review_findings_json": "[]",
        "review_completed": "false", "review_evidence_ref": ""
    }
    result = execute_workflow(review, base_review)
    assert result["status"] == "review_not_run" and result["clean_review_claim"] is False
    completed = dict(base_review, review_completed="true", review_evidence_ref="artifact://review/12")
    result = execute_workflow(review, completed)
    assert result["status"] == "review_completed_no_findings"
    finding = {"id":"F-1","severity":"high","file":"src/app.ts","line":7,
               "explanation":"Missing authorization check","evidence":"Handler accepts untrusted project id","confidence":0.95}
    with_finding = dict(completed, review_findings_json=json.dumps([finding]))
    result = execute_workflow(review, with_finding)
    assert result["status"] == "review_completed_with_findings" and len(result["findings"]) == 1
    bad_finding = dict(finding, file="README.md")
    result = execute_workflow(review, dict(with_finding, review_findings_json=json.dumps([bad_finding])))
    assert result["status"] == "invalid_findings"
    result = execute_workflow(review, dict(completed, review_evidence_ref=""))
    assert result["status"] == "invalid_input"

    brain = by_id["search-engineering-brain"]
    brain_input = {
        "project_id":"demo","query":"auth policy",
        "authorized_scopes_json":'["global","project:demo"]',
        "retrieved_records_json":json.dumps([
            {"source_id":"S1","title":"Global rule","snippet":"Least privilege","provenance":"policy.md#L1","scope":"global","review_state":"reviewed"},
            {"source_id":"S2","title":"Other project","snippet":"secret","provenance":"other.md","scope":"project:other"},
            {"source_id":"S3","title":"Missing provenance","snippet":"text","scope":"global"}
        ]),
        "top_k":5
    }
    result = execute_workflow(brain, brain_input)
    assert result["status"] == "ok" and [x["source_id"] for x in result["records"]] == ["S1"]
    assert result["excluded_count"] == 2 and result["authorization_owner"] == "hub"
    result = execute_workflow(brain, dict(brain_input, authorized_scopes_json="[]"))
    assert result["status"] == "scope_denied" and result["records"] == []

    summary = by_id["summarize-verified-changes"]
    summary_input = {"diff_summary":"Added auth guard","changed_paths_json":'["src/auth.ts"]',
                     "verification_evidence_json":"[]","known_risks_json":"[]","open_questions_json":"[]"}
    result = execute_workflow(summary, summary_input)
    assert result["verification_status"] == "not_run"
    result = execute_workflow(summary, dict(summary_input, verification_evidence_json='[{"command":"pnpm test","exit_code":0}]'))
    assert result["verification_status"] == "passed"
    result = execute_workflow(summary, dict(summary_input, verification_evidence_json='[{"command":"pnpm test","exit_code":1}]'))
    assert result["verification_status"] == "failed"
    result = execute_workflow(summary, dict(summary_input, verification_evidence_json='[{"command":"pnpm test","exit_code":null}]'))
    assert result["verification_status"] == "incomplete"
    result = execute_workflow(summary, dict(summary_input, verification_evidence_json='[{"command":"pnpm test","exit_code":"0"}]'))
    assert result["status"] == "invalid_evidence"
    result = execute_workflow(summary, dict(summary_input, verification_evidence_json="not-json"))
    assert result["status"] == "invalid_input"


def main():
    registry = read_json(REGISTRY_PATH)
    if registry.get("dsl_version") != "0.7.0":
        fail("registry DSL version must be 0.7.0")
    profile = registry.get("execution_profile", {})
    if profile != {
        "mode": "deterministic-code-only",
        "model_calls": False,
        "network_calls": False,
        "external_tool_calls": False,
        "credentials_required": False
    }:
        fail("prototype execution profile must remain deterministic and credential-free")
    entries = registry.get("workflows", [])
    if len(entries) != 4 or len({entry["id"] for entry in entries}) != 4:
        fail("expected exactly four uniquely identified workflow prototypes")
    workflows = {}
    for entry in entries:
        workflow = validate_workflow(entry)
        workflows[entry["id"]] = workflow
        if not entry["path"].endswith(entry["id"] + ".dsl.json"):
            fail(f"{entry['id']}: registry path does not match workflow id")
    run_cases(workflows)
    print("Validated 4 Dify DSL 0.7.0 workflow prototypes and 18 deterministic behavior assertions.")


if __name__ == "__main__":
    main()
