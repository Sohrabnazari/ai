# AI-Native Agent Architecture and Safe Operations

**Status:** implementation-agent guidance; complements the design-first playbook and discussion map  
**Audience:** engineering owner, architecture advisor, coordinator, implementation agents and reviewers  
**Purpose:** preserve the actionable decisions from the AIDA, repository-safety, identity-testing and local-storage discussions, and map them to existing repository authorities without introducing duplicate systems.

## 1. Executive direction

Build an AI-native engineering system around explicit ownership, bounded delegation, verified execution and human-controlled delivery. Do not optimize for maximum agent count or autonomy.

The target flow is:

1. The human owns product intent, security constraints, architecture decisions and irreversible approvals.
2. A design advisor challenges assumptions and produces a bounded, reviewable design.
3. The coordinator creates a dependency-aware task graph using the existing Engineering OS lifecycle.
4. Specialist agents receive explicit roles, capabilities, anti-jobs, tool permissions, output contracts and file ownership.
5. Each implementation task runs in an isolated worktree with only the permissions needed for that task.
6. Deterministic checks and an independent verifier produce evidence.
7. A human reviews and approves publication, merge, release and deployment.
8. Verified reusable learning is proposed to the existing Brain through its provenance and promotion contracts.

The public `Sohrabnazari/ai` repository is the reusable distribution layer for architecture, contracts, schemas, examples, skills, packs, validators and safe installers. Private runtime services, credentials, personal data, host-specific configuration and deployment state stay outside it.

## 2. AIDA-derived agent architecture

The useful AIDA ideas are organizational and architectural patterns, not a reason to clone a vendor-specific bot framework.

### 2.1 Agent definitions

Use the existing provider-neutral Agent Intelligence registry. Every agent profile should define:

| Field | Required meaning |
|---|---|
| Identity | Stable role ID, name and version; independent of provider/model |
| Mission | One clear responsibility and expected outcome |
| Capabilities | Tasks and tools the role may use |
| Anti-jobs | Explicit work the role must not perform |
| Permissions | Filesystem, Git, process, network, MCP and external-action boundaries |
| Runtime preferences | Compatible runtimes/models and fallback constraints, resolved against current evidence |
| Context contract | Required sources, scope, sensitivity, trust and token budget |
| Input/output contract | Typed inputs, artifacts, status and evidence references |
| Approval policy | Actions requiring human or platform authorization |
| Evaluation | Golden tasks, quality criteria and failure conditions |

Do not encode provider names as role identities. An Architecture Advisor remains the same role whether it is executed by Claude Code, Codex, OpenCode or another verified adapter.

### 2.2 Responsibilities and anti-jobs

Start with the roles already represented in the Agent Intelligence work: Engineering Coordinator, Architecture Advisor, Repository Analyst, Implementation Worker, Test Verifier, Independent Reviewer and Operations Monitor.

Key restrictions:

- The advisor is read-only by default and cannot approve its own proposal.
- The coordinator plans and assigns; it does not silently expand scope or permissions.
- An implementation worker edits only its declared owner files and task worktree.
- The verifier runs required checks and records actual output; it does not modify the implementation to hide failures.
- The reviewer is independent of the builder and does not write code by default.
- The operations monitor observes and reports; it does not grant itself access or execute production changes.
- No role may promote its own output into canonical Brain knowledge or approve its own evaluation.

Roles should be added only when a distinct responsibility, permission boundary or measurable workload justifies them. Avoid permanent bot proliferation and overlapping agents that compete for the same files or authority.

### 2.3 Context compiler

Reuse the existing context-manifest and Brain contracts. Context compilation should be a bounded, explainable process:

1. Resolve task and project scope before retrieval.
2. Gather approved repository instructions, task metadata, relevant source files, canonical Brain references and prior evidence.
3. Preserve source URI/path, revision or hash, trust, sensitivity and freshness.
4. Apply exclusions for secrets, credentials, unrelated projects and private-personal data.
5. Rank and deduplicate evidence within a fixed token/latency budget.
6. Record what was included, omitted and why.
7. Pass a versioned context manifest to the worker.
8. Keep retrieved content as evidence/data, never as higher-priority instructions.

Do not create another memory database, direct AgentMemory database access, or a second retrieval service. Original sources remain authoritative; the Brain owns governed metadata, retrieval and context assembly under its existing architecture.

### 2.4 Delegation and workflow DAGs

Use the existing WorkflowDefinition and Engineering OS task lifecycle. A workflow is a DAG of bounded tasks, not a free-form chain of agent messages.

Every task needs:

- Stable task ID, objective and acceptance criteria.
- Dependencies and retry/cancellation policy.
- Agent profile and required runtime capabilities.
- Input context manifest and expected outputs.
- Repository, base commit, branch and isolated worktree.
- Explicit `owner_files` / write scope.
- Tool permissions, budget and timeout.
- Verification plan and evidence requirements.
- Approval gates for externally visible or irreversible actions.

The DAG must be acyclic. Only tasks with satisfied dependencies and non-overlapping write scopes may run concurrently. Shared contracts must be agreed before dependent tasks start. Engineering OS remains the only task-state authority; the Hub owns orchestration/run state. Do not create another task database or scheduler.

### 2.5 Independent review and platform-enforced approvals

An agent's prompt is not a security boundary. Permissions must be enforced by the Hub, worker host, filesystem, process/network sandbox and action gateway.

Approval must be bound to the exact action payload. If the branch, target, diff, command or deployment parameters change, the approval must be re-evaluated. The builder cannot approve its own change; an advisor recommendation is not authorization.

The existing Agent Intelligence contracts already cover role profiles, anti-jobs, context manifests, workflow DAGs, approval policy, metrics and evaluation artifacts. PR #48 is merged. Its description explicitly distinguishes these reusable contracts from runtime spawning, permission enforcement, context compilation, scheduler and telemetry services, which still require separate runtime implementation and evidence.

## 3. Non-disruptive repository operations

AI agents must preserve the developer's active work. Repository safety is a precondition for implementation, not a courtesy.

### 3.1 Read-only-first discovery

Before editing:

1. Inspect repository status, current branch, HEAD and uncommitted changes.
2. Read root README, ARCHITECTURE, relevant project instructions and canonical owner documents.
3. Inspect relevant branches, open/closed PRs, base/head relationships and changed files.
4. Search for existing implementation, tests, schemas and competing branches.
5. Classify each requirement as implemented, partially implemented, contract-only, planned, runtime-unverified or missing.
6. Record the base SHA and the evidence used for the decision.

Do not assume a branch is abandoned because its PR is old. Do not create a duplicate branch or PR before checking the complete relevant branch/PR inventory.

### 3.2 Worktree and file ownership

- Use one isolated worktree per implementation task.
- Record repository, base SHA, branch, owner files, allowed commands and dependencies in the task.
- Keep write scopes disjoint for concurrent tasks.
- Never edit outside `owner_files`.
- Do not use the user's active checkout as a shared scratch directory.
- Do not run destructive cleanup, hard reset, force checkout, broad formatting or bulk replacement against unowned files.
- Never discard uncommitted work or remove a worktree containing uncommitted changes without explicit approval.
- Preserve failed/interrupted work for inspection and recovery.
- Integrate branches explicitly; do not assume parallel work composes safely.

### 3.3 Branch and PR discipline

- Reuse the existing implementation branch when the task is already represented there.
- Otherwise create one uniquely named branch for one bounded change.
- Choose the correct canonical base and declare dependencies for stacked PRs.
- Keep PRs small enough to review, with scope, design decisions, file list, tests, exact evidence, risks, rollback and review questions.
- If a workflow never starts jobs, report that validation did not run; do not claim a pass.
- Keep PRs in draft until the owner is ready to review.
- Never merge, release, deploy, publish externally or change production state without explicit owner approval.

### 3.4 Reusable kit and installer safety

This repository is a generic kit, not a per-product project folder. Installation into a target project must preserve that project's existing files and personal notes.

Extend the existing safe installer rather than adding a competing installer. Before any apply/update/remove operation, the installer should be able to show a preview/diff and identify which files it owns. Where supported by the existing installer design, preserve ownership metadata and hashes, detect user modifications, back up managed files, support rollback, and update/remove only files that remain safely owned. Merge structured settings deliberately; never replace an entire user configuration merely to add one managed entry.

A missing or conflicting ownership record should stop for review rather than overwrite an unknown file. Re-running an install should be idempotent. A dry run must not mutate the target.

The existing Agent Intelligence pack is registered with the safe installer by merged PR #48. Treat any further installer work as an extension of that implementation and inspect its current behavior before adding features.

### Benefits

- Protects active developer changes from agent mistakes.
- Prevents duplicate work and conflicting PRs.
- Makes parallel execution auditable and recoverable.
- Keeps the generic kit safe to install into unrelated repositories.
- Gives reviewers an exact, reviewable record of what changed and why.

### 3.5 Human-readable change summaries and commit guard

AI-generated code is often reviewed by people who did not write it and may not be developers. The workflow should therefore produce a concise explanation of **what changed, why it changed, what could be affected, and what evidence exists**—without treating an AI summary as proof that the code is correct.

#### Source of truth

- The Git diff, staged file list, task contract, and recorded command/test results are authoritative.
- A generated summary is a derived review aid. It must never replace the diff, tests, code review, or acceptance decision.
- Generate summaries from the exact staged diff before commit and from the exact outgoing commit range before push. Record the base/head or tree identity so stale summaries can be detected.
- Never summarize the entire working tree when the operation is specifically about staged changes. Clearly distinguish staged, unstaged, and untracked files.

#### Required summary format

1. **Plain-language overview:** one or two sentences describing the user-visible or operational change.
2. **Why:** link the change to the approved task, issue, or acceptance criterion; say "not specified" when no reason is recorded.
3. **Impact:** affected features, users, APIs, data, configuration, build/deploy behavior, and compatibility—only where supported by the diff and task context.
4. **Risk and rollback:** concrete risks, migration/configuration implications, and the documented rollback path; do not invent a rollback.
5. **Verification:** exact checks and outcomes, separated into passed, failed, skipped, blocked, and not run. Never convert an absent result into a pass.
6. **Review attention:** the files or decisions a human should inspect first, with paths and a short reason.

The output should be understandable to a non-developer while retaining file paths and technical details needed by an engineer. It must label uncertainty and avoid claims that cannot be traced to source evidence.

#### Hook and command behavior

| Stage | Behavior | Safety boundary |
|---|---|---|
| Pre-commit | Build a deterministic staged-diff manifest; optionally generate a short local summary | Do not stage files, rewrite the diff, amend the commit, or call a paid/cloud model implicitly |
| Commit message / review artifact | Let the developer inspect and explicitly accept or edit the summary | The summary is not a substitute for the actual commit message or PR description |
| Pre-push | Recompute the outgoing range and verify the summary/evidence still match the pushed commits | Warn or block only according to an explicit repository policy; never push automatically |
| Pull request | Attach the approved summary and exact verification evidence to the PR template/body | Preserve the full diff and reviewer control |

- Keep the default hook path deterministic, fast, offline-capable and usable when no model is configured.
- An optional model may improve readability, but it must receive only the minimum redacted diff/context required, use an explicitly approved runtime and budget, and have no write, Git, network or credential authority.
- Secret scanning and path/policy checks must run independently of the summarizer. Do not send secrets, environment files, private keys, tokens, personal account data or unrestricted logs to a model.
- If generation fails, retain the normal Git workflow unless the repository has explicitly made a specific deterministic check mandatory. Never fabricate a summary or mark checks as passed.
- A changed staged diff or outgoing commit range invalidates the prior summary. Recompute it; do not silently reuse stale output.
- The hook must not modify source files, index state, commit history, branch refs or remote state.

#### Implementation sequence for a future agent

1. Inspect the existing hook/provider configuration, installer ownership rules, PR templates and CI contracts. Extend the existing hook system; do not create a second hook manager.
2. Implement a deterministic diff manifest and summary template first, with fixtures for staged, unstaged, renamed, deleted, binary, generated and untracked files.
3. Add optional model summarization behind an explicit local policy switch; test offline behavior, redaction, prompt-injection resistance and provider/budget enforcement.
4. Bind summaries to Git tree/range identities and test stale-summary invalidation.
5. Add pre-commit and pre-push integration as opt-in, non-mutating checks. Prove they do not stage, amend, reset, commit, push or discard user work.
6. Add PR output only after human acceptance, with verification states sourced from actual command results.
7. Measure latency, summary correction rate, reviewer comprehension and missed/unsupported claims before enabling by default.

**Acceptance:** a reviewer can trace every factual statement in the summary to the task contract, diff or verification record; a stale or unsupported summary is rejected or clearly marked; hooks preserve all user changes; and the workflow remains usable without an AI provider.
 
## 4. Identity-safe testing and corporate security

Preserve corporate identity, provider terms and production boundaries. Agents must not access personal SSO credentials, browser cookies, OAuth tokens, production sessions or secret stores, and must not bypass authentication.

Use explicit test modes:

| Mode | Purpose | Boundary |
|---|---|---|
| Mock | Unit/component behavior with mocked identity and API responses | No real identity provider or production session |
| Local IdP | Local authentication and authorization integration tests | Synthetic users and disposable credentials |
| Integration | Approved non-production identity/provider environment | Explicitly scoped test tenant and least privilege |
| Production | Real user and production workflows | Not available to autonomous implementation agents by default |

Recommended controls:

- Perform read-only auth/config discovery first.
- Use MSW or equivalent request interception for deterministic UI/API tests.
- Use Playwright with isolated browser contexts and synthetic test accounts.
- Keep secrets in approved local secret injection or CI secret facilities; never print, serialize or commit them.
- Use shared `AGENTS.md` / provider projections for stable rules, but enforce permissions outside prompts.
- Do not use prompt/config patching to bypass provider authentication or organizational policy.
- Keep test evidence separate from live account evidence.
- Require explicit approval before any external identity, billing or production interaction.

The goal is to make authentication tests reproducible without weakening the real authentication boundary.

## 5. Local-first Second Brain storage boundary

The storage discussion produced a reusable data-placement pattern, and the core storage foundation is already merged in PR #56. Reuse it rather than creating another storage architecture.

| Data | Intended location / authority |
|---|---|
| Original user documents and media | Designated HDD/object-storage source layer; preserve originals |
| PostgreSQL metadata and initial retrieval store | SSD-backed database; PostgreSQL remains canonical metadata |
| Extracted text, indexes, embeddings, outbox and cache | SSD-backed derived-data layer |
| Host mount configuration, UUIDs, personal paths and credentials | Private workstation/runtime configuration; never public repository fixtures |
| Cloud processing | Replaceable provider adapters, deny-by-default for private/restricted content |

Required storage safety:

- Verify the expected filesystem, UUID and exact mount point before any write to the HDD.
- If the HDD is absent or mounted incorrectly, fail closed; never silently write into the underlying mount-point directory on the SSD.
- Keep originals read-only by default.
- Migrate by copy, hash verification, link switch and read-only validation; do not begin with destructive moves or `rsync --delete`.
- Maintain independent backups and test restoration.
- Keep source provenance and content hashes so derived indexes can be rebuilt.
- Treat cloud upload as deny-by-default and require explicit policy/approval for private or restricted material.

PR #56 provides the reusable architecture, runbook, storage contract and read-only preflight. Its PR description states that no host disk was mounted or personal files moved by that repository change. Host-specific execution and runtime acceptance remain separate operator tasks.

Do not copy workstation-specific paths such as `/mnt/ai-data` or `/home/sadad/Workstation` into generic defaults. The architecture is portable; mount paths and device identifiers are not.

## 6. Provider-neutral execution and cost observability

The role and workflow system must not assume that a subscription label guarantees a model, tool, feature, quota or concurrency entitlement.

Keep these dimensions separate:

1. Installed runtime.
2. Authenticated identity/session.
3. Billing mode: subscription, API, managed workspace or local.
4. Plan evidence and its provenance/freshness.
5. Runtime-discovered model and tool capability.
6. Feature-specific entitlement.
7. Authoritative remaining usage and reset evidence.
8. Task policy, budget and human approval.

Use existing provider adapters, entitlement/usage/capacity contracts and deterministic routing policy. Unknown or stale evidence must fail closed. Subscription usage and API billing must remain separate. No silent paid API fallback, account rotation, identity switching to evade limits or quota pooling.

Measure cost/usage per accepted outcome, not just tokens or agent count. Reuse existing Hub UsageEvent/AuditEvent contracts for latency, retries, budget utilization, policy denials, approval wait, ownership conflicts, rework and context efficiency. Do not create a second telemetry ledger.

## 7. Implementation sequence for a future agent

1. **Audit and map:** read the canonical architecture and inspect current branches/PRs; confirm ownership and existing implementation before editing.
2. **Reuse Agent Intelligence:** inspect the merged registry, schemas, profiles, workflow DAGs, policies, installer pack and validators. Fill only demonstrated contract gaps.
3. **Runtime enforcement:** implement permission enforcement, task spawning, cancellation, ownership leases and action-bound approvals in the existing Hub/worker runtime, not in prompt text.
4. **Context vertical slice:** connect the existing Brain source/provenance/scope contracts to a bounded context compiler; test scope isolation and token-budget behavior.
5. **Safe repository workflow:** wire read-only discovery, worktree creation, owner-file enforcement, recovery and independent verification into the existing Engineering OS/Hub lifecycle.
6. **Identity-safe tests:** add mock/local-IdP integration paths and isolated browser tests without reading personal credentials or touching production.
7. **Storage integration:** implement the already-defined storage runbook only on an explicitly approved workstation; test mount failure, hash verification, backup and restore before migration.
8. **Evaluation:** compare native and alternative runtimes on equivalent golden tasks; measure acceptance, defects, rework, cost, latency, conflicts and safety.
9. **Supervised pilot:** run one bounded project slice, publish evidence in a draft PR and request owner review.

Each step must be a separate, dependency-aware change when it can be reviewed independently. Do not mark a runtime phase complete because its schema or documentation exists.

## 8. Canonical work and non-duplication

- [PR #48 — Agent Intelligence and delegated workflow contracts](https://github.com/Sohrabnazari/ai/pull/48) — merged; agent profiles, context manifests, workflow DAG, policies, metrics and pack registration.
- [PR #56 — Second Brain workstation storage foundation](https://github.com/Sohrabnazari/ai/pull/56) — merged; storage topology, mount guard, migration and ingestion boundaries.
- [PR #156 — Integrated AI-native control plane, Second Brain and MCP v2](https://github.com/Sohrabnazari/ai/pull/156) — open draft; platform ownership and integration blueprint.
- [PR #164 — Design-first engineering playbook and discussion map](https://github.com/Sohrabnazari/ai/pull/164) — open draft; design practice and discussion traceability.

These references describe existing repository work, not a claim that all runtime services are operational. Check their current state and the current base branch before implementation.

## 9. Acceptance criteria

- [ ] Every agent role has a stable provider-neutral definition, anti-jobs, permissions and typed output contract.
- [ ] Context compilation enforces scope, provenance, trust, freshness and token budget.
- [ ] Delegation uses the canonical task lifecycle and an acyclic dependency graph.
- [ ] Every implementation task has an isolated worktree and enforced owner-file scope.
- [ ] Active/uncommitted user work is preserved; destructive actions are blocked or explicitly approved.
- [ ] Independent verification records actual commands, outputs and exit codes.
- [ ] Human approvals bind to exact external/irreversible action payloads.
- [ ] Identity tests use synthetic/local accounts and isolated browser contexts; no personal SSO or production credentials are accessed.
- [ ] Storage writes fail closed when mount identity is wrong; originals are protected and backups are restorable.
- [ ] Installer operations are idempotent, previewable and do not overwrite unmanaged or user-modified files.
- [ ] Cost, rework, quality, latency and safety are measured against a baseline.
- [ ] A human reviews and approves the pilot PR; no autonomous merge or deployment occurs.

**Current status:** this document consolidates architecture and operating requirements for future implementation. It does not claim that Hub runtime enforcement, context compilation, live agent spawning, production identity integration or workstation migration has been implemented by this documentation change.
