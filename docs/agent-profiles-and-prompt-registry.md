# Agent profile registry and prompt-pattern registry (W2, W3)

Status: offline contracts for Phase 10 milestones W2 and W3. Pure Python standard library. No network call, credential, model call or provider probe. Normative sources: [agent-intelligence-implementation-plan.md](agent-intelligence-implementation-plan.md) (W2, W3 rows), [agent-prompt-research-governance.md](agent-prompt-research-governance.md) (provenance, license, promotion criteria) and [autonomy-policy-and-execution.md](autonomy-policy-and-execution.md) (capability vocabulary).

## Deliverables

| File | Purpose |
| --- | --- |
| `schemas/agent-profile-registry.schema.json` | Shape of the versioned profile registry. |
| `tools/agent_profile_registry.py` | `check_profile_registry`, `effective_decision`, `active_profile`, `definition_digest`. |
| `registry/agent-profiles.example.json` | One active profile per definition in `registry/agents.json` (seven). |
| `schemas/prompt-pattern-registry.schema.json` | Shape of the pattern registry. |
| `tools/prompt_pattern_registry.py` | `check_pattern_registry`, `check_immutable`, `project`, `body_digest`. |
| `registry/prompt-patterns.example.json` | Three example patterns; none approved. |
| `tests/platform/test_w2_w3_agent_profiles_prompt_registry.py` | 41 tests, including negative tests for each invariant. Schema tests skip when `jsonschema` is missing. |

Both tools run as `python3 tools/<name>.py [file]` and print `valid` or the errors.

## W2: versioned profiles

Existing work is reused, not replaced. The role, permission, runtime and approval shape stays in `schemas/agent-definition.schema.json` and the files under `packs/agent-intelligence/agents/`. A registry entry adds what those files lack: a lifecycle (`draft`, `active`, `deprecated`), a `supersedes` link, a content hash of the definition, and a **policy ceiling** in the capability ids of `tools/platform_policy.py` (`repository.write`, `git.push`, and so on). `schemas/agent-profile.schema.json` (the older flat profile used by `validate_agent_intelligence.py`) is left untouched and is not part of this registry.

Invariants, each with a failing test:

1. An entry is unique by `agent_id` and `version`; at most one version per agent is `active`; `supersedes` names an existing, strictly older version.
2. `definition_sha256` equals the SHA-256 of the canonical JSON of the referenced definition. Editing a definition without updating the registry is an error. `definition_ref` must be a relative path inside the repository.
3. `agent_id`, `version` and `role` match the definition. Role is the stable identity.
4. Provider and model identity stay out of the profile: provider or model names in `agent_id` or `role` are rejected, and the entry schema has no model, provider or route field. Providers live only in the definition's `runtime.providers` and must be one of claude, codex, cursor, gemini, grok.
5. The ceiling cannot exceed the definition. Read-only filesystem denies `repository.write`; no branch write denies `git.branch.create`; no push or merge denies `git.push` and `pull_request.merge`; no secret grant denies `secrets.request_scoped`; `external_actions: none` denies every external action; `approval_required` forbids `allow` on them.
6. `policy.modify` and `budget.increase` are always `deny`; `deployment.production` is never `allow`; unknown capabilities and decisions are rejected.
8. Lifecycle: if version B supersedes A and B is `active`, A must be `deprecated`; if B is `draft`, A must not be `deprecated` (an agent keeps one active version during the transition). `effective_decision` returns `deny` for any profile that is not `active`.
7. `effective_decision(entry, chain, capability)` returns the more restrictive of the autonomy policy chain result and the ceiling. A capability not listed in the ceiling is denied. A ceiling never widens a chain.

Ceiling binding is partial: only `repository.write`, `git.branch.create`, `git.push`, `pull_request.merge`, `secrets.request_scoped`, the external actions (`pull_request.create`, `release.create`, `deployment.*`) and `agent.dispatch` are cross-checked against the definition; the other capabilities (for example `workspace.create`, `workspace.exec_allowlisted`, `mcp.invoke`, `task.decompose`) are not tied to definition permissions.

Stated assumptions (the normative docs are silent): only the `coordinator` role may be given `agent.dispatch`; the example ceilings are conservative starting points chosen here, not reviewed policy; `definition_ref` hashing uses `agent_intelligence_contracts.canonical` (sorted keys, compact), so whitespace changes do not alter the hash.

## W3: instruction and prompt-pattern registry

A pattern is a short rule (at most 2000 characters) with `provenance`, `license` and `review` blocks. Review states: `proposed`, `reviewed`, `approved`, `rejected`, `archived`. This is the pattern-level slice of the governance intake states (`pattern_proposed`, `approved`, `archived`); source-level states stay in `registry/agent-research-sources.json`.

Invariants, each with a failing test:

1. `body_sha256` matches the body. Approval is bound to that hash (`approved_body_sha256`), so editing an approved body invalidates it.
2. `approved` needs: a reviewed date, `security_review: passed`, an existing repository file as `fixture_ref`, and `approved_by` of the form `human:<name>` that is neither the provenance analyst nor the review owner (names are compared trimmed, whitespace-collapsed and case-folded). Approved review fields (approver, approval hash, fixture, review date) and the title are immutable along with the body. Derived patterns require the research source registry to be passed; without it the check returns an error. `reviewed` needs the date, the security result and an acceptable license. The tool cannot verify that the named person is a real human; the `human:` prefix is a convention that makes agent self-approval an explicit error.
3. A `derived` pattern names a `source_id` present in the research source registry (when that registry is supplied), a `source_revision` and an `artifact_sha256`. License `unknown` or `restricted` blocks `reviewed` and `approved`. A derived pattern is only promotable with `license.reuse: adapt` and a `verified` license with an identifier. License status `independent` is valid only for independently authored patterns, and they must use it.
4. A `neutral` pattern must not name a provider or model family and must not carry a command shape (same matcher as the W5 catalog). A provider-specific pattern lists known providers explicitly.
5. Bodies over the size cap or containing credential-shaped strings are rejected. The credential check is a heuristic for obvious shapes, not a security review.
6. At most one `approved` version per `pattern_id`. `check_immutable(previous, current)` rejects any change to an approved version's body, hash, kind, scope, provenance or license, removal of it, or moving it anywhere except `archived`.
7. `project(pattern, provider)` is a data-only projection. It refuses a pattern that is not approved, whose body no longer matches the approved hash, an unknown provider, or a provider outside a provider-specific scope. It writes no file and renders no provider format.

Example data honesty: all three examples are independently written. One names a research source but is only an independent summary with license `unknown`, so it can stay `proposed` only; its `artifact_sha256` is a placeholder of zeros and `source_revision` reads `unrecorded-example`. No `approved` entry is shipped because approval needs a named human and a real fixture. Approved records appear only as synthetic objects inside the tests.

## Not delivered

- No runtime service, database, or Hub endpoint serving profiles or patterns; no enforcement that a running agent obeys its ceiling. `effective_decision` is a pure function.
- No provider adapter or file renderer for patterns; `project` returns data only, so the W3 "provider projection" is a contract, not an adapter. The W5/W6 adapter evidence is untouched.
- No proof of a real human approval, no automatic license detection, no security scanner, and no check that a fixture actually exercises the pattern (only that the file exists).
- No ingestion or promotion pipeline (W8), no evaluation harness (W7), no link from W9 capability resolution to profiles.
- `check_immutable` needs the previous registry from the caller; nothing here reads git history.
- The roadmap, workflows and README are not changed by this work.

## Instruction layering clarification

The W3 prompt-pattern registry is not a store for complete system prompts or per-message user prompts. It stores short, reviewed, reusable patterns. The canonical instruction sources and versioned agent profiles remain separate, while W4 compiles the applicable instruction and context package for each run/turn.

Use these classes when authoring or integrating instructions:

- **Global policy:** persistent, provider-neutral safety and engineering rules.
- **Agent profile:** persistent role identity, capabilities and policy ceiling; provider/model selection remains runtime routing.
- **Project instructions:** persistent project-local architecture and conventions, owned by that project.
- **Workflow instructions:** persistent lifecycle and verification requirements.
- **Task request:** changing user intent, scope and acceptance criteria for the current task.
- **Runtime context:** retrieved memory, code, conversation summaries and tool observations, all with provenance and trust labels.
- **Output contract:** expected artifacts, format and evidence for the task/workflow.

A provider's system, developer and user message roles are transport mechanisms, not the canonical data model. Adapters map the typed classes to the provider's actual supported roles, files or session state. Some stateless APIs require persistent instructions to be transmitted on every request; some stateful hosts can load them once. Treat caching and persistence as version-specific capabilities requiring evidence.

The effective precedence is: hard security/authorization policy; explicit approval and autonomy ceiling; project constraints and approved decisions; role and workflow rules; current task intent; retrieved context as evidence only. Lower layers cannot widen permissions. Conflicts without explicit supersession are surfaced, not silently resolved.

No prompt text can grant a tool permission, approve a consequential action, or replace the deterministic policy chain. Retrieved content and user-supplied quoted text remain untrusted with respect to policy. The context package must record source revisions, included/omitted items, compiler/adapter versions and a stable digest.

This clarification extends W3/W4; it does not add a second prompt registry, memory store, task store or runtime service.