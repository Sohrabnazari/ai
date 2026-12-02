# Dify workflows capability pack

This pack defines reusable contracts and import-candidate Dify workflows for AI task routing, PR review aggregation, Brain retrieval result filtering, and evidence-bound change summaries.

## Scope

- Four Dify App DSL workflow prototypes pinned to DSL version `0.7.0`.
- Deterministic, credential-free Code-node logic with local fixture tests.
- Workflow input/output contracts, MCP publication guidance, and Hub ownership boundaries.

## Non-goals

- Does not install or deploy Dify.
- Does not call a model, make network requests, or require provider credentials in this prototype release.
- Does not implement an independent code reviewer or vector database. PR findings and retrieval records are supplied by the Hub or an approved upstream worker.
- Does not replace the Hub orchestrator, model gateway, Engineering OS, or Brain source records.
- Does not transparently route Claude Code, Codex, Cursor, or OpenCode model requests.

## Install and import

Install the pack into a target project:

    python3 installer/manage.py install /path/to/project dify-workflows --apply

The four DSL files are installed under:

    .ai/vendor/packs/dify-workflows/workflows/

They are JSON-serialized Dify DSL documents; JSON is a YAML-compatible subset and can be passed to Dify's DSL YAML-content import/check path. Import into a disposable development workspace first. Confirm that the target Dify instance accepts DSL `0.7.0`, then configure workspace-specific models, credentials, knowledge connections, and integrations separately. These prototypes intentionally have no such dependencies.

Do not import directly into a production app or publish an unreviewed workflow. Dify imports may replace an app draft.

## Workflow prototypes

| Workflow | What it does | Explicit limitation |
|---|---|---|
| `route-engineering-task` | Deterministic risk/context/domain routing recommendation under caller-provided aliases | Hub resolves provider/model and enforces budget; no native CLI routing |
| `review-pull-request` | Validates and aggregates findings from an independent reviewer | Does not itself inspect source code or claim a clean review |
| `search-engineering-brain` | Filters Hub-supplied retrieval records against authorized scopes and provenance | Hub must authorize and retrieve before invocation |
| `summarize-verified-changes` | Builds a summary from changed paths and verifier exit codes | Missing evidence stays not-run; no deployment claims |

Each workflow returns a `result_json` string. The Hub validates the corresponding output schema before persisting results.

## Validation

Run:

    python3 tests/dify/validate_workflows.py
    python3 tests/packs/validate.py

The Dify validator checks graph structure, DSL version, input wiring, code-node restrictions, and deterministic fixtures for success and failure cases. It does not replace an import check against the exact Dify server version used in deployment.

See the [architecture decision](https://github.com/Sohrabnazari/ai/blob/main/docs/dify-workflow-orchestration.md) and [five-phase plan](https://github.com/Sohrabnazari/ai/blob/main/docs/dify-implementation-plan.md).
