# Phase 12 — Workspace-wide Agent and Brain Integration

**Status:** reusable contracts and policy are defined; local discovery, provider execution, and runtime orchestration are not yet implemented or verified.

## Goal

Make the AI kit usable across the complete developer workspace rather than one repository. It must discover code repositories, Git worktrees, the personal Brain/vault, planning documents, and installed AI tools without copying personal data into this public repository.

This repository remains a distribution source. It does not become the user's private Brain, local workspace index, task database, credential store, or running orchestration server.

## Existing foundations

Phase 12 composes the current provider integrations, shared engineering instructions, capability packs, safe installer, Brain source contracts, Engineering OS task/ownership contracts, AI Coding Hub architecture, and Phase 10 agent workforce. It must not introduce a second installer, duplicate task database, second agent registry, or competing Brain store.

## Workspace discovery contract

The runtime discovers the workspace root from an explicit environment/config override, then known workspace markers. It does not hardcode machine-specific absolute paths in tracked files.

Default relative roots:
- Code/: repositories and linked Git worktrees.
- Memory/ and Brain/: private knowledge roots, if present.
- Planning/: plans and project coordination.
- Documentation/: durable reference documents.
- Software Engineering/ and Learning Journey/: approved learning/reference material.

Discovery records relative paths, repository identity, default branch, worktree relationships, project Brain references, and detected agent configuration. Symlinks are resolved for inventory but are not followed outside explicitly approved roots. Git worktrees remain separate execution boundaries even when they share an object database.

Project registry entries link a repository to its Project Brain location. Project Brain documents remain owned by that project (or its explicitly configured shared-docs location); this public repository stores only reusable templates and examples.

## Agent roles and provider routing

The logical roles are stable across providers:
- **Sol — advisor:** plans the task, reviews architecture/risk/acceptance criteria before implementation, and performs final acceptance review.
- **Luna — runner:** executes bounded implementation, test, and documentation tasks.
- **Independent reviewer:** performs a fresh, read-only review; it should not be the same execution context that authored the change.

Provider/model mapping is configuration, not identity:
- Claude Code: Opus for Sol; Haiku for Luna; the interactive session model remains separately configured.
- Codex: Sol and Luna map to the Codex adapter, but the exact model is user-configured and must be checked against the installed CLI version. Do not invent a Codex model ID.
- Cursor, Gemini CLI, OpenCode, Grok Build, and GitHub Copilot are optional adapters. Enable only when detected and when their actual instruction, subagent, tool, and model capabilities are verified.
- A provider that cannot run parallel subagents must use sequential execution or an external orchestrator; do not claim unsupported parallelism.

Do not assume a role alias creates a background daemon. Sol is invoked at planning and acceptance gates; Luna is invoked for assigned work. Always-on means required at those workflow gates.

## Task lifecycle

Each engineering task records a stable ID, title, type, priority, scope, problem statement, acceptance criteria, dependencies, owner-file allowlist, assigned role/provider/model, repository/base revision/worktree/branch, test plan, exact commands and exit codes, evidence references, retries, approvals, PR URL, and reviewer result.

1. Intake and repository/worktree inspection.
2. Sol produces a plan, risk assessment, dependency graph, and file ownership proposal.
3. Human approves architecture-changing or high-risk plans.
4. Scheduler assigns independent tasks to Luna or a capability-matched runner.
5. Each task receives its own worktree and branch. Parallel tasks must have disjoint write scopes.
6. Runner implements and adds or updates tests.
7. Independent reviewer checks the diff read-only; runner addresses accepted findings.
8. Verification captures exact test/lint/type/build commands and exit codes.
9. Sol checks acceptance criteria and evidence.
10. A PR is opened for human review. Merge and deployment remain manual approvals.
11. Durable decisions and verified project learnings are proposed to the correct Brain scope.

Statuses: backlog, ready, in_progress, blocked, review, qa, done. Engineering OS remains the source of truth for task state; the Hub stores execution attempts and usage, not duplicate task records.

## Brain and privacy boundaries

The private Brain is not a global prompt attachment. Context is assembled just in time after scope authorization.

Defaults:
- read-only access to Memory/Brain/Planning;
- allowlist-only indexing of text, Markdown, and configuration files;
- exclude secrets, environment files, credential stores, encrypted memory, medical/health records, financial records, receipts, PDFs, archives, and media by default;
- do not log raw private content in task events, telemetry, PRs, or public artifacts;
- store relative paths and opaque IDs, not absolute local paths;
- preserve source provenance, scope, sensitivity, and trust state;
- require explicit review before canonical writes or promotion from project/private scope to global scope.

Only durable, relevant decisions, architecture records, runbooks, and verified learnings should be proposed for Brain updates. Do not dump full conversations, raw logs, or every agent trace into the vault.

## Git and execution safety

- Inspect status, branch, remotes, worktrees, and uncommitted changes before mutation.
- Never reset, clean, force-push, overwrite user changes, or work on a shared branch.
- Use one task branch and Git worktree per task.
- Require disjoint write scopes for parallel execution; serialize conflicts.
- Require human approval for pushes, PR creation when policy requires it, merges, deployments, migrations, auth/security changes, secrets, and destructive operations.
- Do not auto-merge or auto-deploy.

## Six-phase delivery plan

| Phase | Scope | Exit evidence | Contract status |
|---|---|---|---|
| 12.1 | Workspace discovery and repository/worktree inventory | Relative-path inventory contract, project-to-Brain links, symlink/worktree rules | Defined |
| 12.2 | Provider-neutral role routing | Sol/Luna role contract and Claude/Codex mappings with model validation rules | Defined |
| 12.3 | Brain access and privacy policy | Read-only defaults, allowlist indexing, exclusions, approval boundaries | Defined |
| 12.4 | Local discovery and adapter capability probes | Read-only inventory CLI, private local root overrides, and temporary-workspace tests; real local scan pending | Tooling implemented |
| 12.5 | Durable orchestration and isolated parallel execution | Working task DAG, worktree scheduler, independent review, evidence capture | Planned |
| 12.6 | Controlled multi-repository pilot and rollout | Successful end-to-end pilot, rollback/install report, measured cost and reliability | Planned |

**Contract/tooling progress:** 4/6 phases have artifacts (67%).  
**Runtime progress:** 0/6 phases verified (0%).

These are phase counts, not effort-weighted completion estimates. The local workspace and provider CLIs have not been inspected by this repository change.

## Read-only inventory CLI

Run from the repository checkout:

    python3 tools/workspace_inventory.py --root /path/to/workspace

The default command emits JSON to stdout, does not read project/Brain file contents, and only checks configured roots and Git markers. Add --probe-provider-versions to execute detected CLIs with --version (5-second timeout). Persisting an inventory requires an explicit --output Planning/agent-orchestration/inventory.json; other output paths are refused. The inventory contains relative paths and provider presence/version metadata only.

### Private workspace-root overrides

The tracked registry supplies portable defaults. A local JSON overlay can add or remove approved discovery roots without changing the public repository or weakening its security policy.

Create a private file inside the workspace, for example `Planning/agent-orchestration/workspace-policy.json`:

```json
{
  "workspace": {
    "code_roots": ["Code", "Projects"],
    "knowledge_roots": ["Brain", "Memory", "Planning", "Documentation"]
  }
}
```

Run:

```bash
python3 tools/workspace_inventory.py --root /path/to/workspace --config Planning/agent-orchestration/workspace-policy.json
```

The overlay can change only `code_roots` and `knowledge_roots`. It cannot override Brain access, sensitive-data exclusions, provider routing, Git safety, approvals, or write permissions. The config file must resolve inside the workspace; roots must be relative, unique, and traversal-free. External symlink escapes are rejected. Keep the local file private/ignored; never commit machine-specific paths or Brain data.

The reusable overlay contract is `schemas/workspace-policy-overlay.schema.json`, with an example at `tests/platform/fixtures/workspace-policy-overlay.example.json`.

## Acceptance checklist

- [ ] Detect configured code roots, repositories, worktrees, and symlinked Project Brain roots without escaping approved paths.
- [ ] Detect installed provider CLIs and report exact versions/capabilities; do not infer model support.
- [ ] Validate provider routing for Sol and Luna, including fallback behavior.
- [ ] Prove private/medical/financial/credential material is excluded before indexing or retrieval.
- [ ] Demonstrate read-only Brain access and approval-gated canonical writes.
- [ ] Run two independent tasks in isolated worktrees and reject overlapping write scopes.
- [ ] Capture test evidence, reviewer findings, cost/usage, and PR links.
- [ ] Complete one supervised pilot in a selected repository before enabling workspace-wide execution.

## Files

- Machine-readable policy: registry/workspace-orchestration.json
- Policy schema: schemas/workspace-orchestration.schema.json
- Example inventory: tests/platform/fixtures/workspace-inventory.example.json
- Deterministic validator: tests/platform/validate_workspace_orchestration.py

## Explicit non-claims

This phase does not install tools on the user's machine, scan their private Brain, read local credentials, run provider CLIs, create a live scheduler, or deploy a Hub. Those require a local runtime and explicit user-controlled installation/approval.
