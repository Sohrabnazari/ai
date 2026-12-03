# Agent Intelligence contracts (W4, W5, W6)

Status: offline contracts for Phase 10 milestones W4 (scope-safe context compiler), W5 (provider-neutral workflow catalog) and W6 (provider compatibility and version registry). The code is pure Python standard library. It makes no network call, reads no credential and probes no provider.

Normative sources: [agent-intelligence-architecture.md](agent-intelligence-architecture.md) (context compilation contract, provider adapters, security invariants), [agent-intelligence-implementation-plan.md](agent-intelligence-implementation-plan.md) (W4-W6 rows and exit gates), and [provider-compatibility.md](provider-compatibility.md) (the five providers and their instruction loading).

## Deliverables

| Deliverable | Purpose |
| --- | --- |
| `tools/agent_intelligence_contracts.py` | `compile_context`, `check_compile_result`, `check_workflow_catalog`, `require_valid_catalog`, `topological_order`, `resolve_capability`, `make_capability`, `check_compat_registry`, `lookup`, `version_in_range`. |
| `schemas/context-compile-result.schema.json` | Shape of a compile result. Its `package` block matches `schemas/context-package.schema.json`, plus content hashes. |
| `schemas/workflow-catalog.schema.json` | Shape of the provider-neutral workflow catalog. The step action enum is the same as `schemas/agent-workflow.schema.json`. |
| `schemas/provider-compatibility-registry.schema.json` | Shape of the per-provider, per-CLI-version capability registry. |
| `registry/workflow-catalog.example.json` | Seven example workflows (research, plan, implement, review, verify, handover, memory proposal) over six neutral capabilities. |
| `registry/provider-compatibility.example.json` | Entries for claude, codex, cursor, gemini and grok only. |
| `tests/platform/test_agent_intelligence_contracts.py` | Unit tests for the invariants and failure paths. Schema checks run when `jsonschema` is importable and skip otherwise. |

## W4: scope-safe context compiler

`compile_context(task, candidates, budget_tokens=..., created_at=...)` returns `{schema_version, package, content_sha256, package_sha256}`.

- The task names `project_id`, `agent_id`, `task_ref` and `allowed_scopes` (a subset of `global`, `project`, `private`).
- Each candidate names `source_id`, `scope`, `project_id` (or null), `sensitivity`, `trust`, `revision`, `content`, `priority`, and optionally `token_estimate`.
- Exclusion order, first match wins, and each exclusion is reported in `package.omissions` with a reason and no content:
  1. `secret` (sensitivity `secret`): never included, whatever the scope.
  2. `quarantined` (trust `quarantined`): raw or unknown-origin material stays out.
  3. `other_project`: a project-scoped source whose `project_id` is not the task's (including null), or any source tagged with a different project.
  4. `out_of_scope`: the source's scope is not in `allowed_scopes`.
  5. `duplicate`: identical content already included from a higher-priority source.
  6. `budget`: the source does not fit the remaining token budget.
- Eligible sources are ordered by priority (highest first), then `source_id`. Output does not depend on input order.
- `package` has the same fields as `context-package.schema.json`. `package_id` is `ctx-` plus 16 hex characters derived from the task, scopes, budget and included content hashes.
- `package_sha256` is the SHA-256 of canonical JSON over `{package, content_sha256}`. Any change to an included item, its content or its omissions changes the hash.
- Token cost is the larger of the source's `token_estimate` (when given) and about four characters per token. A source cannot claim zero tokens.
- `source_id` must match `[A-Za-z0-9._:/-]{1,128}`.
- For `secret` and `quarantined` sources the omission report carries only `redacted-` plus the first 16 hex characters of the SHA-256 of the id. The raw id never appears in the output.
- `created_at` is required, so the same inputs always give the same output.

`check_compile_result` re-checks the invariants on a result: budget not exceeded, every item authorized by the package scopes, no source both included and omitted, content hash keys equal to the included items, and the package hash matches.

Known gap: `check_compile_result` cannot prove that a source was not secret, because sensitivity is not stored in the output. The guarantee comes from `compile_context` excluding secret sources before output is built. The tests check that secret content never appears in the serialized result.

## W5: provider-neutral workflow catalog

A catalog lists its capability vocabulary and its workflows. Each workflow has a kind (`research`, `plan`, `implement`, `review`, `verify`, `handover`, `memory_proposal`), a purpose, required capabilities and steps. Each step has an action from the agent-workflow action enum, a neutral description, `depends_on`, its own capabilities and outputs.

`check_workflow_catalog(catalog, compat=None)` returns a list of errors. An empty list means valid. It checks:

- Neutral fields do not name a provider or model family. Matching is by substring after removing spaces, `_` and `-`, so `ClaudeCode`, `claude_code` and `Opus` all match. Terms: claude, claudecode, codex, cursor, gemini, grok, opencode, chatgpt, copilot, aider, opus, sonnet, haiku, gpt, anthropic, openai. The check covers workflow ids and purposes, step ids and descriptions, output names and capability ids. Neutral prose fields also reject command shapes (backticks, `$ `, slash commands, `--flags`, `npm`, `git `, and similar). The matcher fails closed, so an innocent word that contains a term is rejected too.
- Capability ids are dotted and contain no provider name.
- Every capability a workflow or step uses is declared by the catalog, and a step's capabilities are a subset of its workflow's.
- Step ids are unique and every `depends_on` refers to an existing, different step.
- The dependency graph is acyclic (`topological_order` raises on a cycle).
- With a W6 registry, every declared catalog capability must resolve to at least one provider entry. `resolution="supported"` (default) requires a record marked supported with documented or observed evidence and a reference. `resolution="recorded"` accepts any record and is for vocabulary checks only. Support for one provider and version is decided by `lookup` (see W6).

## W6: provider compatibility and version registry

Each registry entry is a provider, a CLI version range (comma-separated comparators on X.Y.Z, for example `>=1.0.0,<2.0.0`), and a list of capability records. Each record has:

- `capability`: a dotted neutral id.
- `support`: `supported` or `unsupported`.
- `evidence_level`: `documented`, `observed` or `unverified`.
- `evidence_ref`: a repository path or official source, or null.

Version ranges for one provider must not overlap (`check_compat_registry` reports overlapping pairs). Adjacent ranges such as `>=1.0.0,<2.0.0` and `>=2.0.0,<3.0.0` are allowed.

Rules:

- `make_capability` refuses `supported` unless the evidence level is `documented` or `observed` and `evidence_ref` is non-empty.
- `check_compat_registry` enforces the same rule on raw registry data, and refuses providers outside claude, codex, cursor, gemini and grok.
- `lookup(registry, provider, version, capability)` returns `supported: true` only when the provider is known, exactly one entry covers the version, the capability is recorded, its evidence level is `documented` or `observed`, its evidence reference is a non-empty string, and it is marked `supported`. Anything else returns unsupported with a reason. Evidence level `unverified`, `verified`, null, or a missing reference all count as unsupported.
- Versions must be plain ASCII `X.Y.Z`. Pre-release, build-suffixed, whitespace-padded or non-ASCII-digit versions return unsupported from `lookup`. `parse_version` raises `ValueError` on them.

## Invariants

1. Secret sources never appear in a context package, and secret content never appears in serialized output.
2. Out-of-scope, other-project and quarantined sources are dropped and reported. Scope is checked before budget.
3. The token budget is never exceeded. Priority decides what fills it.
4. Compile output is deterministic for the same inputs, and its hash changes when any included content changes.
5. A workflow catalog is provider-neutral. Provider names and provider commands are rejected in neutral fields. Dependency graphs are acyclic.
6. Every catalog capability resolves to a provider entry.
7. A capability is supported only with documented or observed evidence and a reference. Unverified is treated as unsupported.
8. Provider differences stay explicit. The example registry does not claim parity across providers.

## Example data and evidence

The example registry records one documented capability per provider: `instructions.project`, taken from the compatibility matrix in [provider-compatibility.md](provider-compatibility.md). Every other capability is `unverified` and `unsupported`. Version ranges are `>=0.0.0` placeholders. No real CLI version has been observed or pinned here, so no capability is claimed beyond what the repository documents.

Honest outcome for the example workflow catalog: none of its six capabilities (repository.read, repository.write, command.run_allowlisted, agent.delegate, memory.propose, handover.write) has documented or observed evidence for any provider. Each has two or more recorded entries, but zero supported entries. The catalog therefore passes only with `resolution="recorded"`, and fails with the default `"supported"`. The tests assert this outcome. Making these capabilities resolve as supported needs real evidence (for example an observed CLI run) recorded in the registry first. This change was not faked.

## Not included

- No runtime compiler service. Nothing here retrieves from the Brain, ranks sources, or serves an endpoint. The `brain.compile_context` surface named in the architecture doc is still a proposed boundary.
- No live provider probing. Nothing runs a provider CLI, reads its version, or tests a capability. The change-monitoring process for compatibility claims is not implemented.
- No provider adapter that renders a catalog into provider files. The W5 exit gate (two adapters consuming one workflow intent) is therefore not met by these contracts; they only show that the data resolves for at least two providers.
- No conflict resolution between sources (the `conflicts` field is always empty), no ranking model, and no freshness rules beyond the recorded revision.
- No evaluation harness (W7) and no research ingestion (W8).
- No changes to the roadmap registry, existing schemas, or validators.
