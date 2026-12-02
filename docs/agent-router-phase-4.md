# Orchestrator Phase 4 — Agent Router

## Scope

This is the deterministic role-to-model policy layer for the four-module AI-assisted development orchestrator. It does not replace the separate Phase 11 task-aware model/skill router, and it does not execute agent sessions.

## Role profile

| Role | Provider | Alias |
|---|---|---|
| Advisor / planner | Claude Code | Opus |
| Implementer | Claude Code | Haiku |
| Explorer | Claude Code | Haiku |
| Reviewer | Claude Code | Haiku |
| Verifier / test worker | Claude Code | Haiku |
| Documentation worker | Claude Code | Haiku |

The profile is intentionally narrow. Task-aware model routing remains a separate policy layer; this profile preserves the initial orchestrator role defaults.

## Evidence gate

A role is routable only when an operator-generated preflight record matches:
- provider: `claude-code`;
- exact role alias: `haiku`, `sonnet`, or `opus`;
- scenario: `bounded_workspace_edit`;
- status: `passed`;
- exit code: `0`;
- CLI version and output/result digests are present.

Haiku evidence cannot unlock Opus. A synthetic fixture, missing record, failed run, or malformed evidence blocks dispatch. The router never substitutes a different model or provider.

Generate evidence outside the repository:

~~~bash
python3 tools/claude_code_preflight.py smoke --model opus --evidence /private/path/opus-preflight.json
python3 tools/claude_code_preflight.py smoke --model haiku --evidence /private/path/haiku-preflight.json
~~~

Resolve a role:

~~~bash
python3 tools/agent_router.py resolve --role advisor --evidence /private/path/opus-preflight.json
python3 tools/agent_router.py resolve --role implementer --evidence /private/path/haiku-preflight.json
~~~

The resolver returns a JSON decision with a reason code and SHA-256 evidence reference. It does not print local evidence paths, credentials, raw prompts, raw outputs, or raw session identifiers.

## Safety boundaries

- Provider/model fallback is disabled.
- The router does not grant tools, write scopes, workspace access, or task completion authority.
- Role assignment is allowlisted; workers cannot self-promote.
- Route availability is distinct from billing-mode verification and from actual subscription allowance.
- No synthetic fixture is accepted as operator evidence.
- Evidence files are created with owner-only permissions and cannot overwrite existing files.
- The local preflight uses the operator's existing CLI authentication; run it only in the intended billing/authentication environment.

## Phase plan and progress

Phase 4 contains six subphases:
1. Role profile and defaults — added.
2. Strict preflight evidence contract/privacy — added.
3. Route-decision schema and blocked example — added.
4. Deterministic fail-closed resolver — added.
5. Validator, regression suite, and CI — pending CI.
6. Separate Hub runtime integration — planned.

Artifact coverage is 4/6 (66.7%); CI acceptance and live runtime integration are not claimed. The focused orchestrator plan has six phases; Phase 1 is complete, Phases 3 and 4 are in progress, and Phases 2, 5, and 6 remain planned or contract-ready pending their runtime evidence.
