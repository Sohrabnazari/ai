# Personal AI Toolchain Integration

Status: Phase 11 contract and integration design. This is a reusable, sanitized profile and policy contract, not a live provider runtime or a copy of a user's private configuration.

## Goal

Make an existing developer AI environment usable by the AI Native platform without replacing its native configuration or creating competing sources of truth. The integration must discover and normalize existing provider settings, skills, MCP servers, agent definitions, instruction files, hooks, and Git worktrees; then expose them to Engineering OS and the AI Coding Hub through explicit, auditable contracts.

This repository remains the distribution plane. User-level settings and credentials stay on the user's machine or in an approved secret store. Project-specific settings stay in the project repository. The remote hub must not copy local credentials or assume that a consumer subscription is equivalent to API access.

## Existing environment inventory represented by the example

The example profile is based on the supplied inventory, not a live scan of a machine:

| Area | Existing source | Integration behavior |
|---|---|---|
| Shared instructions | `AGENTS.md`, `CLAUDE.md` | Keep AGENTS as the shared source; provider files are pointers or provider-specific additions |
| Canonical project config | `ai.config.json`, `ai.config.json.example` | Parse through a versioned adapter; do not replace the existing schema silently |
| Skills | `.agents/skills/`, `skills-lock.json` | Discover the 26 existing skill directories, index metadata/dependencies, and load only task-relevant skills |
| MCP | `.mcp.json`, `.cursor/mcp.json` | Read both, normalize server identity, report drift, and require per-role grants |
| Claude | Claude Code settings and hooks | Use the existing authenticated CLI session only after a local capability/auth probe |
| Grok | Grok CLI configuration | Use the existing authenticated CLI session only after a local capability/auth probe |
| Cursor | `.cursor/rules/`, `.cursor/agents/`, `.cursor/mcp.json` | Treat Cursor as an IDE/configuration source, not an additional model provider |
| Legacy agent/tool config | `.codex/agents/`, `.codex/config.toml`, `.codex/hooks.json` | Preserve and inventory; do not activate Codex as a model provider in this profile |
| Other agents | Existing agent markdown/TOML definitions | Normalize to provider-neutral roles; generate provider-native projections only where supported |
| Git isolation | Existing worktrees and branch guard | Reuse worktree conventions; enforce one writer per worktree and non-overlapping path claims |

The MCP inventory in the example contains: `docs-manager`, `graphify`, `nx-mcp`, `playwright`, `chrome-devtools`, `next-devtools`, `antd`, `context7`, and `breaking-changes`.

## Provider and subscription policy

Only Claude Code and Grok are enabled as model providers in the example profile.

- Two Claude subscription slots and one Grok subscription slot are represented as account references, not credentials.
- The two Claude slots are separate identities. Do not share credentials, transparently switch accounts, or pool quotas.
- A slot is usable only after a local probe confirms the installed CLI version, account identity, non-interactive mode, session continuity, structured events, cancellation, permission behavior, and actual entitlement compatibility.
- Do not infer API access from a consumer subscription. Do not convert subscription access into API billing or proxy consumer credentials through the hub.
- No GPT, Codex, Gemini, or other model provider is enabled. Existing Codex files are preserved as inactive compatibility artifacts; Cursor remains an IDE.
- Fixed subscription fees may be reported as declared monthly commitments. Do not fabricate per-token costs or quota percentages when the provider does not expose reliable usage data.

The example's routing is a policy preference, not a claim that all account slots can execute concurrently:

| Role | Preferred slot | Fallback | Default permissions |
|---|---|---|---|
| Planner / architect | Claude account A | Grok, if explicitly allowed | Read, plan, propose |
| Independent reviewer | Claude account B | Grok in a fresh read-only session | Read-only |
| Implementer / debugger | Grok | Claude account A, if explicitly approved | Bounded workspace write |
| Test / verification | Grok | Claude account B, read-only analysis | Run allowlisted checks; no approval authority |
| Coordinator | Deterministic orchestrator | None | Task scheduling and state transitions only |

Both Claude slots use the same provider family. They are account isolation slots, not different models or independent model capabilities.

## Configuration resolution

Resolve configuration in this order:

1. User/global defaults.
2. Repository configuration.
3. Worktree configuration.
4. Workflow configuration.
5. Task/session overrides.

More-specific configuration may narrow or replace ordinary values. It must never widen a security boundary inherited from a broader scope. Provider allowlists, secret access, MCP grants, protected-branch rules, and approval requirements are intersected/restricted, not unioned.

Keep native source files in their current locations. The platform stores a normalized snapshot with source paths, hashes, parser version, and discovery time. Generated provider configuration is a projection and must be deterministic, reversible, and opt-in.

## Skills registry

- Treat `.agents/skills/` as the canonical local skill source for this environment.
- Discover each `SKILL.md` and its metadata; use `skills-lock.json` for pinned sources/versions where present.
- Build a registry of IDs, descriptions, tags, dependencies, supported roles, and required tools.
- Do not load all 26 skills into every prompt. Select skills by task type, repository stack, role, and dependency graph.
- Keep skill content immutable during a run; record the selected skill IDs and hashes in the run snapshot.
- Do not copy or rename existing skills as part of discovery.

## MCP registry and least privilege

Normalize `.mcp.json` and `.cursor/mcp.json` into one read-only inventory before changing anything. A server record should include stable ID, source file, command/transport, required environment variable names (never values), declared capabilities, role allowlist, risk class, health result, and configuration hash.

Suggested default grants:

| MCP server | Initial role access | Policy |
|---|---|---|
| docs-manager, context7 | Planner, implementer, reviewer | Read-only documentation |
| graphify | Planner, explorer, reviewer | Read-only knowledge graph by default |
| nx-mcp | Implementer, test engineer | Project-scoped; command allowlist |
| playwright, chrome-devtools | Test engineer, verifier | Browser/test workspace only |
| next-devtools | Implementer, test engineer | Local development project only |
| antd | Frontend implementer, reviewer | Documentation/read-only |
| breaking-changes | Planner, reviewer | Read-only compatibility analysis |

These are initial policy suggestions; actual tool capabilities must be inspected. Unknown servers remain disabled until reviewed. Secrets are supplied at runtime through environment injection or a secret manager, never written to the profile, logs, fixtures, or artifacts.

## Autonomy modes

- **Supervised:** human approves the plan, write scope, high-impact tool calls, commit/PR publication, merge, and release.
- **Semi-autonomous (default):** agents plan, implement, test, and review within approved scope. Humans handle exceptions and approve PR publication/merge/release.
- **Highly autonomous:** allowed only for explicitly allowlisted low-risk tasks. Protected-branch writes, merge, deployment, secret access, destructive Git/DB actions, CI/security-policy changes, and budget/scope expansion remain approval-gated.

Autonomy is selected per task/session, but the most restrictive applicable global/repository policy wins. Approval binds to the exact action payload hash and expires when the payload changes.

## Orchestration and worktrees

1. Engineering OS owns task state and dependencies.
2. AI Coding Hub owns provider sessions, run attempts, MCP invocation policy, budgets, and normalized usage events.
3. A task contract contains acceptance criteria, owner paths, allowed roles/providers/MCPs, skills, budget, timeout, autonomy mode, and required verification commands.
4. A scheduler creates or assigns an isolated task worktree from a recorded base commit.
5. Ownership leases reject overlapping writers; independent DAG nodes may run concurrently.
6. Each run persists events, output hashes, changed paths, tool calls, test exit codes, and artifacts.
7. A separate reviewer inspects the actual diff and verification evidence. A worker cannot approve its own output or mark the Engineering OS task complete.
8. Push, PR publication, merge, release, deployment, and destructive operations are approval-gated according to policy.

## Observability

The runtime should report provider slot, provider/CLI version, role, task/run IDs, elapsed time, cancellation/exit reason, selected skill IDs, MCP invocations, changed paths, test results, and usage fields actually emitted by the provider. Subscription commitment reporting is separate from metered API cost. Missing usage data must be displayed as unavailable, not zero.

The profile is configuration metadata; it is not a credential vault, a runtime database, a provider proxy, or proof that an account is authenticated.

## Rollout

1. Read-only discovery and configuration drift report.
2. Validate provider CLI/auth capability without changing login state.
3. Validate skill metadata and MCP server definitions; keep unknown tools disabled.
4. Normalize agent roles and instruction inheritance.
5. Add provider adapters and task-scoped routing.
6. Add worktree/DAG execution, ownership leases, cancellation, and recovery.
7. Enforce autonomy policy and action-bound approvals.
8. Connect test/CI/Graphify evidence and usage telemetry.
9. Pilot supervised, then semi-autonomous tasks; enable high autonomy only after adversarial tests.

## Explicit non-goals

- No credentials, tokens, account emails, local absolute paths, or private user settings are committed.
- No automatic account rotation, quota pooling, or subscription/API conversion.
- No silent rewrite of `AGENTS.md`, `CLAUDE.md`, `ai.config.json`, MCP configs, hooks, or native provider settings.
- No Codex/GPT/Gemini model execution in the example profile.
- No claim that provider authentication, Agent Teams, MCP server startup, or remote worker isolation has been tested by this contract.


## Account entitlement preflight

Before enabling a declared account slot, run the [account entitlement preflight](account-entitlement-preflight.md). Account-slot references in this document do not prove the plan tier, current authentication transport, remaining usage, model access, or concurrency. Only a verified provider account/usage setting can establish the plan tier. The preflight's Claude auth probe is read-only and does not extract credentials. Keep unknown slots disabled and do not infer API credits from a consumer subscription.
