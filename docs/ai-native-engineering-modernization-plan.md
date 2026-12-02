# AI Native Software Engineering modernization plan

**Purpose:** safely upgrade the existing AI engineering setup as providers, CLIs, MCP, skills, plugins, hooks, language servers, project toolchains and runtime contracts change.

**Default mode:** read-only inventory first, then one scoped branch/PR per coherent change. No unattended upgrades, credential inspection, permission expansion, merge or deployment.

## 1. Upgrade principles

1. Audit the installed environment and repository before changing anything.
2. Prefer official release notes, provider docs, versioned schemas and reproducible local probes.
3. Separate product version, protocol version, server version, provider plan and runtime entitlement.
4. Preserve the current ownership model: Brain owns knowledge, Engineering OS owns task state, Hub owns runs/policy/usage, workers own isolated execution.
5. Keep subscriptions as the default execution path when the exact account/model/usage evidence supports it. Do not require API PAYG, rotate accounts or pool quotas.
6. Upgrade one layer at a time and keep the previous configuration available for rollback.
7. Generate diffs and tests before applying changes to user settings.
8. Treat unverified runtime behavior as unknown; never infer it from a plan label or package version alone.
9. Keep a human approval gate for project permission changes, external writes, branch pushes, merges, releases and deployments.

## 2. Read-only inventory

Run the inventory from the target workstation and target project. Do not scrape OAuth/session files, browser cookies, keychains, private environment values or account identifiers.

| Area | Read-only inventory | Required evidence |
|---|---|---|
| Host | OS, architecture, shell, CPU/RAM/disk, available space | Sanitized machine report |
| Runtime | Node, Python, package manager, Corepack, Docker, Git | Exact version output and binary path |
| Project | Git remote, default branch, clean/dirty state, worktrees | Repository identity, base SHA and worktree list |
| Build graph | Nx workspace, project graph, targets, packageManager | Nx version, affected targets and task graph |
| Claude Code | CLI/Desktop/IDE versions, installation channel, settings schema | Version, doctor report and config validation |
| Providers | Configured providers, role aliases, auth state, model list | Sanitized capability and preflight evidence |
| MCP | Server names, transport, command/package versions, health | Per-server start/connect/read-only probe |
| Hooks | Event, matcher, command, timeout, async/blocking mode | Script hash, permissions, test result and owner |
| Skills | Name, version, description, trigger, dependencies, allowed tools | Manifest, eval set and usage/context footprint |
| Plugins | Marketplace, version, included components and permissions | Provenance, license, context cost and process footprint |
| LSP | Language, server, version, project roots, diagnostics | Startup, definition/reference and diagnostic smoke tests |
| Agent/workflow | Role registry, model mapping, DAG, retry and concurrency limits | Contract validation and runtime preflight |
| Memory | Scope, source IDs, trust, ingestion, retrieval and context assembly | Isolation and provenance tests |
| CI/observability | Workflows, test targets, traces, usage and audit events | Latest run links, job counts and sanitized metrics |

### Safe inventory commands

Use only commands supported by the target environment. Examples:

~~~bash
claude --version
claude doctor
claude mcp list
git status --short --branch
git worktree list
node --version
pnpm --version
python3 --version
~~~

For Claude Code, /doctor is an interactive setup checkup and may propose changes; review its proposal before accepting. claude doctor is the read-only installation diagnostic. Do not paste raw environment output into public issues or PRs.

For Nx workspaces, inspect nx.json, package.json, project configuration and the project graph before selecting affected targets. Use the package manager declared by the repository; this kit uses pnpm examples.

## 3. Compatibility and decision matrix

Every candidate update receives a row in the modernization report:

| Field | Required value |
|---|---|
| Component | CLI, SDK, MCP server, skill, plugin, hook, LSP, Nx, Node, test tool, provider adapter |
| Current version | Exact observed version or unknown |
| Candidate version | Exact target or range |
| Source | Official changelog/documentation URL |
| Compatibility | Supported, conditional, blocked, unknown |
| Breaking changes | API/config/schema/behavior changes |
| Security | Permission, sandbox, network, secret and supply-chain impact |
| Context/cost | Prompt tokens, always-on descriptions, process/startup and provider usage impact |
| Migration | Ordered steps and affected files |
| Rollback | Previous version/config and restore command |
| Acceptance | Compile, schema, unit, integration, smoke and runtime evidence |
| Approval | Required operator decision and exact diff |

Use four decisions:

- **Safe:** compatible, reversible, tests available, no permission or data-boundary expansion.
- **Conditional:** requires a feature flag, local smoke test, explicit account capability, manual migration or owner approval.
- **Blocked:** breaks a safety invariant, lacks required evidence, changes an authoritative source, or cannot be rolled back safely.
- **Defer:** no demonstrated need or measurable benefit.

Do not use the word “latest” as a compatibility policy. Pin versions for shared or production workflows.

## 4. Claude Code setup upgrade checklist

### Instructions and skills

- Keep AGENTS.md/CLAUDE.md short, stable and linked to the correct authority documents.
- Move long procedures into versioned skills with progressive disclosure and supporting files.
- Give each skill a clear trigger, owner, input/output contract, anti-jobs, required tools and evaluation cases.
- Evaluate skill behavior against golden tasks before and after an edit.
- Disable automatic invocation for destructive or infrequent procedures when appropriate.
- Remove duplicate instructions only after comparing the source and every provider projection.

### Hooks and automatic checks

- Use PreToolUse for deterministic pre-action checks and scope validation.
- Use PostToolUse with Write/Edit matchers for formatters and cheap changed-file checks.
- Use FileChanged for a deliberately small literal watch list when edits can come from Bash or external processes.
- Use async hooks only for advisory/non-blocking checks; results arrive on a later conversation turn and cannot block the action that already occurred.
- Use a synchronous Stop/TaskCompleted verifier or the Hub's verification state for required acceptance gates.
- Review command hooks as executable code: they run with the user's permissions.
- Test behavior in interactive and non-interactive/SDK modes. Workspace trust differs.
- Do not let a hook mark an Engineering OS task complete or approve a PR.

Official reference: https://code.claude.com/docs/en/hooks

### MCP

- Use the MCP v2 compatibility workstream as the current baseline.
- Keep automatic protocol negotiation enabled. Do not set global legacy overrides.
- Keep current stdio servers unless server-specific probes justify migration.
- Prefer Streamable HTTP for new remote request/response servers; legacy SSE is deprecated.
- Pin package versions before team rollout and capture per-server start/connect/tool evidence.
- Keep server tools least-privilege, project-scoped and auditable.
- Do not treat a configured MCP server as proof that it is healthy or protocol-compatible.

Official reference: https://code.claude.com/docs/en/mcp

### Plugins and LSP

- Install plugins only after reviewing marketplace/source provenance, license, version, included agents/skills/hooks/MCP servers, process startup and permissions.
- Measure context cost: skill/agent descriptions can remain in context each turn even when full skill content loads only when invoked.
- Disable unused plugins rather than accumulating them.
- Use LSP for language-aware diagnostics and navigation; keep compiler, type-check, lint, test and runtime verification as independent gates.

Official references:
- https://code.claude.com/docs/en/plugins/overview
- https://code.claude.com/docs/en/how-claude-code-works

## 5. Multi-agent and orchestration upgrades

- Keep agent role IDs independent of provider/model names.
- Resolve Opus advisor and Haiku worker aliases from fresh local runtime evidence.
- Keep provider adapters replaceable; no provider-specific orchestration state.
- Bound worker count by verified provider capacity, usage, host resources and task conflicts—not subscription multipliers.
- Use one worktree per implementation task and reserve non-overlapping owner-file scopes.
- Keep Explorer, Reviewer and Verifier read-only by default.
- Retry as a new immutable run attempt; preserve prior logs and decisions.
- Treat agent output as a proposal. Only tools, tests, exit codes and independent evidence can satisfy acceptance.
- Start any always-on supervisor in report-only mode. Add scheduled action only after false-positive, cost, recovery and approval behavior is measured.

Reuse:
- docs/agent-intelligence-architecture.md
- docs/ai-development-orchestrator.md
- docs/ai-development-orchestrator-plan.md
- docs/agent-orchestration-integration.md
- docs/remote-ai-hub-architecture.md
- docs/claude-subscription-orchestration-architecture.md

## 6. Second Brain upgrades

Do not replace the current Second Brain architecture with a single large RAG database.

1. Keep Markdown/source files canonical and preserve project ownership.
2. Add indexes, IDs, backlinks and metadata before adding more infrastructure.
3. Implement hybrid search with PostgreSQL full-text and pgvector; evaluate against a golden query set.
4. Add reciprocal rank fusion and bounded relationship expansion only after establishing a baseline.
5. Keep entities/relationships relational in PostgreSQL initially.
6. Add Qdrant or a graph database only when measured recall, latency, scale or graph traversal requirements justify it.
7. Keep extraction asynchronous and draft-first; retrieval reads must not depend on live LLM extraction.
8. Enforce scope before retrieval, ranking, deduplication and summarization.
9. Keep original payloads in encrypted object storage and derived indexes rebuildable.
10. Promote project learning to Global Brain only after owner review.

Use the existing Second Brain Core architecture and implementation plan. The private runtime and personal data are not added to this public repository.

## 7. Test-impact and verification upgrade

For every change:

1. Capture base SHA and changed paths.
2. Map changed paths to Nx projects/targets or the repository's declared build graph.
3. Include dependents and shared-library consumers.
4. Select the smallest reliable test set for the change, risk and acceptance criteria.
5. Run type-check, lint, unit, integration, contract and e2e checks as required.
6. Escalate to the full suite for high-risk paths, missing dependency evidence or protected boundaries.
7. Record command, working directory, exit code, duration, test report and commit SHA.
8. Run independent read-only review.
9. Do not mark Done from an agent's statement or a queued/background hook that has not completed.

## 8. Upgrade and rollback workflow

~~~mermaid
flowchart TD
  A[Read-only inventory] --> B[Official source cross-check]
  B --> C[Compatibility and risk classification]
  C --> D{Safe and reversible?}
  D -->|No| E[Block, defer or request approval]
  D -->|Yes| F[Unique branch and scoped migration]
  F --> G[Static validators and regression tests]
  G --> H[Local runtime smoke test]
  H --> I[Independent review and PR]
  I --> J{Human approval}
  J -->|Changes| F
  J -->|Approve| K[Merge / staged rollout]
  K --> L[Monitor and retain rollback path]
~~~

Rollback package for each update must include:

- Previous version and package lock.
- Previous configuration snapshot without credentials.
- Exact files and generated projections changed.
- Restore commands and expected side effects.
- Data/schema migration rollback or forward-fix plan.
- Verification commands and expected outputs.
- Operator approval and rollback owner.

Never overwrite a user's existing settings silently. Generate a diff, validate it, back up the previous file with restrictive permissions, and require explicit approval before applying.

## 9. Deferred infrastructure

Do not add these merely because a video or framework demonstrates them:

- Neo4j or another graph database before relationship-query evaluation.
- Qdrant before pgvector retrieval evaluation.
- Redis/BullMQ before durable PostgreSQL queues demonstrate a throughput/backpressure need.
- Kubernetes before multi-host operations justify it.
- A second orchestrator or agent harness that duplicates the Hub.
- A second memory/task/skill registry.
- API billing, quota pooling or automatic account rotation as a mandatory fallback.
- Always-on autonomous writes, merge or deployment.

## 10. Six modernization phases

| Phase | Scope | Exit evidence |
|---|---|---|
| M1 | Read-only environment and repository inventory | Sanitized inventory and exact version/source evidence |
| M2 | Official compatibility matrix and risk classification | Supported/conditional/blocked/deferred decisions with source URLs |
| M3 | Scoped migration branch and rollback plan | Diff, pinned dependencies, no secret/permission leakage |
| M4 | Static, contract, unit and test-impact validation | Reproducible command results and exit codes |
| M5 | Provider/MCP/hook/LSP runtime smoke and independent review | Per-component evidence and review findings |
| M6 | Human-approved rollout and post-upgrade monitoring | Accepted PR, rollback window, telemetry and follow-up backlog |

Do not report M1–M6 as complete from documentation alone. Each phase requires its exit evidence.

## 11. Modernization report template

Every future upgrade PR should contain:

- Current repository base SHA and branch ancestry.
- Read-only audit scope and exact sources consulted.
- Existing implementation/PRs that overlap and the reuse decision.
- Current/candidate version matrix.
- Breaking changes, security, privacy, cost and compatibility impact.
- Changed files and migration rationale.
- Test-impact selection and required commands.
- CI run links with job-level results.
- Runtime probes and what was not tested.
- Rollback plan.
- Phase count, phase state and progress semantics.
- Explicit review checklist; keep the PR unmerged until owner review.
