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

## Physical workspace layout and Obsidian

The physical workspace must keep knowledge ownership separate from executable project repositories. This is a layout convention over the existing Global Brain / Project Brain scopes, not a new platform plane.

### Recommended sibling roots

```text
Workstation/
├── Brain/                         # Global/private knowledge vault
│   ├── Inbox/
│   ├── Memory/
│   ├── Knowledge/
│   ├── Engineering/
│   ├── Projects/                  # Optional project index/reference notes only
│   ├── Resources/
│   └── Archive/
│
├── Code/                          # Executable Git repositories/worktrees
│   ├── project-a/
│   │   ├── .ai/                   # Generated project AI configuration, if installed
│   │   └── docs/                  # Project-owned architecture, ADRs and runbooks
│   └── project-b/
│
└── Planning/                      # Workspace-level plans and coordination
```

The names are illustrative. Preserve existing workstation paths and repository conventions rather than moving data to match this example.

### Source-of-truth rules

- Keep `Brain/` and `Code/` as sibling roots. Never place application source code, Git worktrees, build output, or dependencies under `Brain/code/{project}`.
- The Global Brain vault owns approved reusable knowledge and private/global notes.
- Each project repository owns its Project Brain source files: project instructions, architecture, ADRs, domain glossary, local conventions, runbooks and verified project learnings. Reuse the repository's existing documentation structure. If none exists, choose a small project-owned documentation location after inspecting that repository.
- An optional `Brain/Projects/{project}` note may act as a project index: stable project ID, repository reference, Project Brain location, and links to important records. It is a navigation/reference record, not a second canonical copy of project documentation.
- If a project explicitly uses a shared documentation repository or external Project Brain location, record that mapping in the project registry. Do not infer it from folder names.
- Do not duplicate project ADRs or architecture documents into the Global Brain merely to make them visible in Obsidian. Promote reusable learnings through the existing reviewed project-to-global process.
- Data and prompts are the durable assets; generated interfaces are projections. When a small personal tool or view is shared, share its data source (or schema plus a synthetic sample) and the prompt or skill that builds it, so the recipient regenerates a version for their own stack. Store the data and the prompt in the Brain or the project; treat generated UI code as rebuildable unless it is reviewed, tested and owned like any other source. This does not apply to production applications, which keep normal ownership, review and release rules. Source: [course-practices crosswalk](ai-native-course-practices-crosswalk.md) §2.5.

### Obsidian's role

Obsidian is an optional human authoring, navigation and graph-visualization surface. It is not the scope authority, permission system, ingestion service, vector database, or required runtime dependency.

- Use the Global Brain directory as the Global Brain Obsidian vault.
- A project repository's Project Brain may be opened as a separate Obsidian vault when useful; retain the repository as its canonical owner.
- Do not assume Obsidian's graph automatically spans separate vaults. Cross-vault and cross-repository relationships must be represented by stable project/source IDs and consumed by the shared ingestion/retrieval layer.
- Avoid symlinking whole project repositories into the Global Brain vault as a shortcut. Any approved external-root indexing must use explicit root allowlists and scope-aware ingestion.
- Markdown links and frontmatter support navigation and metadata, but neither grants access nor changes canonical ownership.

### Folder names and metadata

Folder names are for human navigation only. Numeric prefixes such as `00-`, `10-` and `20-` are optional sorting conventions; they have no effect on Obsidian graph semantics, RAG retrieval, authorization, or agent behavior. Do not require them and do not renumber a vault for technical reasons.

Classify each record using the existing independent dimensions:

- **Type:** what the record is (knowledge, decision, project context, source record, etc.).
- **Scope:** who may access it (`global`, `project`, or `private`).
- **Owner:** the project or private owner required by that scope.
- **Trust/review state:** whether source material or a derived claim is raw, unreviewed, verified, rejected or superseded.
- **Provenance:** canonical source reference, revision/hash where available, and capture/transformation metadata.

A folder path may help an ingestion adapter suggest classification, but it must never override explicit metadata or authorize retrieval.

### RAG and knowledge-graph ingestion

Treat the Global Brain and configured Project Brain roots as distinct canonical source sets. The retrieval service may combine authorized records; it must not flatten their ownership boundaries.

1. Discover roots from explicit workspace configuration and the existing workspace registry; do not hardcode machine-specific absolute paths in shared files.
2. Inventory paths and repository identities read-only before indexing. Respect allowlists, symlink boundaries, file exclusions and project mappings.
3. Resolve and authorize scope before reading, deduplicating, searching, ranking or summarizing content.
4. Preserve canonical source references, project IDs, source revisions/digests and trust state in ingestion records.
5. Build lexical/vector/graph indexes as derived, rebuildable projections. Keep the original Markdown/Git source canonical.
6. For an active project query, combine approved Global Brain knowledge with that project's own records. Other project and private records remain excluded unless an explicit grant authorizes them.
7. Keep graph relationships source-grounded and scope-aware. A graph edge or semantic similarity score never grants cross-project access.
8. Route ambiguous project ownership to an unassigned review queue; never infer ownership from semantic similarity alone.

### Benefits

- Prevents source code, dependencies and generated files from polluting the knowledge vault.
- Preserves one canonical owner for every project decision and implementation record.
- Lets Obsidian remain a lightweight knowledge interface while multiple agents consume the same authorized sources.
- Enables reusable engineering knowledge to be linked across projects without copying restricted project context.
- Makes RAG results more reliable through explicit scope, ownership, provenance and trust metadata.
- Keeps local development usable when Obsidian, the Brain service, vector search or cloud providers are unavailable.

### Future-agent implementation sequence

1. Inspect the actual workspace, existing repositories, Obsidian vaults, project registry, symlinks, Git worktrees and current documentation conventions. Do not move or rename files during discovery.
2. Produce a read-only inventory mapping each root and source to its current canonical owner and proposed scope.
3. Compare the inventory with existing project registry entries and B1–B8/SBC contracts; report conflicts and ambiguous ownership.
4. Propose a migration plan with exact source/destination paths, link impact, backups and rollback. Require owner approval before moving or rewriting user data.
5. Implement only the missing workspace mapping or ingestion adapter behavior, reusing existing contracts and services.
6. Validate scope isolation, provenance, idempotency, symlink boundaries, rebuildability and Obsidian link integrity with synthetic fixtures and a bounded non-sensitive pilot.
7. Measure retrieval quality against the existing lexical/vector baseline before enabling graph expansion or adding storage infrastructure.

### Acceptance criteria

- [ ] Global Brain and Code roots are siblings and no application source/worktree is stored under the Brain root.
- [ ] Each project has exactly one declared canonical Project Brain owner/location.
- [ ] Optional Global Brain project index notes contain references, not copied canonical project documents.
- [ ] Folder names and numeric prefixes have no authorization or retrieval semantics.
- [ ] Obsidian is optional; core retrieval and agent workflows work without an Obsidian runtime.
- [ ] Indexing uses explicit root allowlists and preserves project identity, scope, trust and provenance.
- [ ] Authorization is enforced before candidate lookup and ranking; cross-project access requires an explicit grant.
- [ ] Derived indexes can be rebuilt from authorized canonical sources.
- [ ] Migration is dry-run-first, preserves user changes and includes rollback instructions.

**Status:** this addition is an implementation-oriented clarification to existing workspace, Brain taxonomy, ingestion and retrieval contracts. It does not implement a filesystem migration, Obsidian plugin, ingestion worker, vector/graph database, or live RAG service.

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
