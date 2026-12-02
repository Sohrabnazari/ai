# Claude Code Event-Driven MCP Automation

**Status:** implementation specification; no runtime automation is claimed by this document  
**Audience:** AI Native Software Engineering implementation agents and maintainers  
**Scope:** Claude Code hooks, configured MCP servers, repository-aware after-action automation, and evidence-gated verification.

## 1. Purpose

Make configured MCP capabilities participate in the engineering lifecycle automatically when a relevant action occurs, without starting every MCP server for every edit or creating a second orchestrator.

The intended outcome is an event-driven workflow:

1. Claude Code performs an action.
2. A lifecycle hook identifies the action and changed scope.
3. A deterministic hook, configured MCP tool hook, or existing Hub service runs the appropriate operation.
4. The result is recorded and made available to Claude.
5. Expensive or reasoning-heavy work is delegated to the existing agent/skill workflow.
6. The canonical task verifier decides whether acceptance criteria are satisfied.

This document extends the existing control-plane and discussion-to-implementation documents. It is not a new task database, scheduler, provider router, MCP runtime, or orchestration service.

## 2. Existing repository capabilities to reuse

Repository audit found these relevant foundations:

- PR #150 registers destructive-command and post-edit hooks in installed Claude settings. Reuse its installer merge behavior and scripts; do not introduce a second hook installer.
- PR #156 owns the integrated AI Native control plane, Claude Code hook guidance, MCP v2 compatibility inventory, MCP configuration validation, and existing settings/permission boundaries.
- PR #155 owns MCP SDK 2.0 runtime-readiness work.
- PR #164 owns the design-first playbook and discussion-to-implementation map. This document is a focused operational companion.
- Existing provider, task-state, worktree, usage, evidence, and completion contracts remain authoritative.

The current frontend MCP template already includes Docs Manager, Graphify, Playwright, Chrome DevTools, Next DevTools, Ant Design, Context7, and Breaking Changes. The user's additional Nx MCP and Storybook endpoint are project-specific additions, not assumptions to copy into every generated project.

## 3. Core distinction: server configuration is not tool execution

An MCP server entry in `.mcp.json` or equivalent configuration makes tools available to Claude Code. It does not mean that every tool on that server runs automatically after a file edit.

Claude Code hooks can invoke:
- A command/script for deterministic local work.
- A configured MCP tool directly through a `type: "mcp_tool"` handler, when the server and exact tool name are known.
- A prompt or agent hook for contextual evaluation, only on events that support those handler types.
- An existing Hub endpoint for centralized orchestration, if the canonical Hub contract owns that operation.

Use the actual MCP tool names and argument schemas discovered from the connected server. Never invent names such as `update_graph`, `sync_docs`, or `run_affected` and assume they exist.

A server may be configured but disconnected, still starting, unauthenticated, or unavailable in a particular execution environment. Hooks must report this accurately and must not claim a refresh succeeded when no tool result confirms it.

## 4. Hook selection and event semantics

Use the current Claude Code Hooks Reference as the source of truth for supported event names, handler types, matchers, input schemas, and version requirements. Validate against the installed Claude Code version before rollout.

| Event | Recommended use | Execution policy |
|---|---|---|
| `PostToolUse` | Cheap checks after successful Write/Edit, or after a specific MCP tool call | Narrow matcher; avoid full repository work for each edit |
| `PostToolBatch` | Coalesce a parallel batch and inspect all tool calls once | No matcher; parse `tool_calls`; suitable for one change-set decision |
| `FileChanged` | Observe watched files changed by Bash, external tools, formatters, generators, or other processes | Watch only relevant paths; event is asynchronous |
| `PostToolUseFailure` | Record failed MCP/CLI operations and provide corrective context | Never convert failure into success |
| `SubagentStop` | Validate structured agent output and evidence references | Does not replace independent review |
| `TaskCompleted` | Enforce task-level acceptance evidence | Synchronous gate; canonical task state remains authoritative |
| `Stop` | Final turn-level verification and missing-work detection | Must avoid recursive stop-hook loops |
| `SessionStart` | Fast local environment and state preflight | Use command hooks for launch-time work; MCP servers are not yet available at initial startup |
| `PreCompact` / `PostCompact` | Persist and restore concise workflow checkpoint references | Do not duplicate canonical task state |
| `WorktreeCreate` / `WorktreeRemove` | Initialize isolated workspace metadata and verify cleanup | Never discard uncommitted work automatically |

Important details:

- `PostToolUse` fires for each successful tool call; parallel calls can therefore invoke it concurrently.
- `PostToolBatch` fires once after the complete parallel tool batch resolves and has no matcher. Its input contains `tool_calls`; it is appropriate for one coalesced change-set decision.
- `FileChanged` observes configured watched files regardless of which process changed them. It is asynchronous and should be advisory/refresh-oriented, not the sole blocking acceptance gate.
- `PostToolUseFailure` is useful for failed MCP and command calls. A failed refresh must remain visibly failed or pending.
- `mcp_tool` handlers are not available to `SessionStart` at initial launch or to `Setup`; use a command hook for launch-time checks.
- Hook handlers have event-specific support. Do not assume every event supports prompt, agent, HTTP, command, and MCP handlers.
- Command hooks run with the user's permissions. They are not a sandbox; rely on explicit permissions, sandboxing, path validation, and safe scripts.

## 5. MCP automation policy by server capability

The configured server list is an inventory of available capabilities, not a list of commands to run after every action.

| Server | Appropriate trigger | Recommended behavior | Avoid |
|---|---|---|---|
| `graphify` | Coalesced source-code change batch or watched source change | Refresh derived code graph once per change set using the verified CLI or actual MCP update tool; verify graph artifact freshness | Rebuild on every individual Write/Edit; index generated graph output recursively |
| `nx-mcp` | End of implementation batch or task verification | Query affected projects/targets and dependency impact; run the repository's canonical Nx commands for required targets | Running the full monorepo suite after every edit |
| `docs-manager` | Documentation, public API, schema, configuration, or architecture changes | Invoke the discovered sync/validation tool only when relevant docs changed; preserve human-authored content | Treating an unknown tool as a write-capable sync operation |
| `breaking-changes` | Public API, schema, dependency, generated-client, or contract changes | Run compatibility analysis and attach findings to task evidence | Running on CSS-only or unrelated edits |
| `playwright` | UI behavior changed and the task's test-impact plan requires browser verification | Agent-driven browser tests against a running app, with deterministic fixtures | Starting browser sessions after every file edit |
| `chrome-devtools` | Browser defect, runtime console/network issue, or performance investigation | Targeted diagnosis when a browser session is available | Routine invocation on backend-only changes |
| `next-devtools` | Next.js app changes or Next runtime/build diagnostics | Use the discovered diagnostics tools for relevant Next.js issues | Assuming the MCP server starts or a dev server exists |
| `antd` | Ant Design component/API question during implementation or review | Look up component APIs and supported usage | Running after every edit |
| `context7` | Unfamiliar dependency/API or version-sensitive implementation | Retrieve documentation for the exact package and version | Unbounded generic lookups on every action |
| `core-banking-storybook` | UI component/story changes and Storybook is reachable | Query stories, render/test affected components, verify visual states | Assuming localhost:6006 is available in CI or remote workers |

### Capability discovery contract

Before configuring any `mcp_tool` hook, implementation must:

1. Connect to the configured server and enumerate its tools.
2. Record exact server key, tool name, input schema, read/write side effects, timeout behavior, and minimum server/runtime version.
3. Classify the operation as read-only, derived-artifact write, source write, external side effect, or interactive.
4. Permit automatic execution only for reviewed, idempotent, bounded operations.
5. Require agent reasoning or explicit approval for interactive, destructive, external, or ambiguous operations.
6. Add a fixture or contract test proving the hook invokes the intended tool with the intended input.

Tool names and schemas can change between server versions. Pin server versions for shared/team use and validate the tool contract during installation or doctor checks.

## 6. Graphify refresh design

Graphify is the first recommended automation because its graph is derived repository knowledge that can be regenerated from source.

Preferred execution order:

1. Detect source files changed in the current worktree/change set.
2. Ignore generated files, dependency directories, caches, graph output, build artifacts, and unrelated documentation.
3. Coalesce parallel writes into one refresh request.
4. Acquire a per-worktree lock to prevent concurrent graph rebuilds.
5. Invoke the verified Graphify update command or discovered MCP update tool.
6. Check the command/tool exit status and graph artifact timestamp or content hash.
7. Record repository revision, worktree identity, changed-file set, tool version, duration, result, and artifact fingerprint.
8. Expose the refreshed graph to later Graphify MCP queries.

Do not assume that starting `run-graphify-mcp.mjs` rebuilds the graph. Inspect the wrapper and installed Graphify CLI/MCP tool list to establish the actual update operation. Do not assume a command such as `graphify update .` exists until the installed version is verified.

The graph output is derived data. It must not recursively trigger its own refresh. If the refresh fails, retain the previous artifact, record it as stale, and surface the failure; never report the graph as current.

## 7. Hook handler selection

Use this decision order:

1. **Command hook:** deterministic local command exists and can validate inputs/outputs safely.
2. **MCP tool hook:** exact configured server and tool are known; the operation is idempotent, bounded, and its side effects are acceptable.
3. **Existing Hub service:** the operation is shared across runtimes/workers or requires canonical task state, locks, retries, audit, or centralized policy.
4. **Agent/skill:** the operation needs reasoning, selection among tools, interpretation, or repair decisions.
5. **Human approval:** the operation is destructive, externally visible, irreversible, security-sensitive, or ambiguous.

Example MCP tool hook (illustrative only; replace the server/tool/input with a discovered and tested contract):

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "mcp_tool",
            "server": "example-docs",
            "tool": "validate_changed_document",
            "input": {
              "path": "${tool_input.file_path}"
            },
            "onFailure": "continue"
          }
        ]
      }
    ]
  }
}
```

For a batch-aware command hook, use `PostToolBatch` without a matcher. Parse the `tool_calls` array, extract only relevant paths from known tool input schemas, and pass a normalized change manifest to the existing script/controller. Do not parse tool response text as a substitute for file-system truth.

Do not put speculative MCP tool names in the shared settings template. A template may include disabled examples or a registry entry marked `discovered: false`, but the installer must not activate it until the tool contract is verified.

## 8. Proposed change manifest and execution record

Reuse the existing task/run/evidence identifiers. Do not create another task database.

A normalized change manifest should include:

- `task_id` and `run_id`, when available
- `session_id` and `worktree_id`
- base revision and current revision
- changed paths and change kinds (added, modified, deleted, renamed)
- source category (application, test, docs, schema, config, generated, dependency)
- affected Nx projects/targets, when available
- selected automation operations and their policy reason

Each operation record should include:

- operation ID and idempotency key
- server/tool or command/version
- input fingerprint (never secret values)
- start/end timestamps and duration
- status: skipped, pending, succeeded, failed, stale, or blocked
- exit code or MCP error state
- artifact fingerprint / evidence reference
- retry count and bounded failure reason

Store this through the existing Hub/Engineering OS execution and evidence contracts. Local-only scripts may emit structured JSONL as an adapter, but it must not become a competing canonical task or usage ledger.

## 9. Idempotency, concurrency, and failure handling

- Use a deterministic idempotency key derived from worktree, change-set fingerprint, operation, and tool version.
- Coalesce repeated events and avoid rerunning the same operation when inputs have not changed.
- Use per-worktree locks; never let two agents rebuild or mutate the same derived artifact concurrently.
- Keep the existing maximum of two concurrent writers and exclusive file ownership.
- Apply bounded retries only to transient failures; do not retry validation errors or destructive operations automatically.
- Set explicit timeouts and output-size limits.
- Keep asynchronous operations advisory until their result is observed.
- A missing MCP server, missing tool, invalid schema, authentication requirement, timeout, or error response must produce an explicit unavailable/failed state.
- Do not restart MCP servers after every action. Claude Code manages server lifecycle; hooks invoke a tool only when the relevant operation is selected.
- Do not run expensive test suites, browser sessions, or model-based reviews after each edit.

## 10. Suggested event-to-operation matrix

| Change category | Immediate feedback | Coalesced after-action work | Task acceptance |
|---|---|---|---|
| TS/JS source | Formatter, changed-file lint/type check | Graphify refresh; Nx affected-project analysis | Required unit/integration/E2E tests; independent review |
| React/Next UI | Formatter, lint, type check | Graphify; Storybook/Playwright impact selection | Relevant browser tests and accessibility checks |
| API/schema/contract | Formatter, schema validation | Breaking Changes; docs impact analysis; graph refresh | Contract tests, integration tests, docs review |
| Documentation | Markdown/link checks | Docs Manager validation/sync if supported | Documentation completeness and link validation |
| Dependency manifest/lockfile | Package-manager consistency checks | Breaking Changes and dependency audit | Install, build, affected tests |
| Tests only | Formatter and test-file lint | Targeted test run | Relevant suite and evidence capture |
| Generated/build/graph artifacts | Usually no source automation | No recursive refresh | Verify generator output only when required |

Project-specific metadata (for example Nx project graph and target configuration) determines the exact commands. Do not infer a test command from a server name.

## 11. Installation and configuration boundaries

- MCP server definitions remain in the existing MCP configuration/template.
- Shared project hooks remain in `.claude/settings.json`.
- Machine-specific endpoints, tokens, credentials, and local paths stay in local settings or environment variables and must not be committed.
- Reuse PR #150's idempotent installer merge behavior.
- Reuse PR #156's MCP compatibility registry and validation approach.
- Do not replace user-owned settings or `.mcp.json`; merge only managed, explicitly owned blocks.
- Keep permissions least-privilege. An MCP tool hook does not bypass the tool's server permissions, authentication, or side-effect risks.
- Use `/mcp`, hook diagnostics, and the repository's doctor/compatibility validators to inspect live readiness.
- Record the installed Claude Code version and MCP server versions in runtime evidence.

## 12. Implementation sequence for a future agent

### M1 — Audit and capability inventory
- Inspect current MCP template, project settings, installer merge logic, hook scripts, Graphify wrapper, Nx project configuration, and PR #150/#155/#156/#164.
- Discover actual tools and schemas from each configured MCP server.
- Record version and support matrix; do not change runtime behavior yet.

### M2 — Hook contract and registry
- Extend the existing MCP compatibility/automation registry rather than creating a second server inventory.
- Define event, matcher, handler type, server/tool, input mapping, side-effect class, timeout, failure policy, idempotency, and required runtime version.
- Validate registry entries against schemas and actual discovered tool contracts.

### M3 — Safe deterministic refresh
- Implement Graphify change-set detection, filtering, locking, idempotency, refresh, artifact freshness verification, and structured evidence.
- Add tests for parallel edits, Bash/external file changes, deleted/renamed files, generated outputs, stale graph, missing CLI, timeout, and concurrent worktrees.

### M4 — Targeted project analysis
- Integrate Nx affected analysis and project target selection.
- Add docs and breaking-change triggers only after exact MCP tool contracts are discovered.
- Keep Playwright, Chrome DevTools, Next DevTools, AntD, Context7, and Storybook agent-invoked unless a safe deterministic operation is proven.

### M5 — Task-level verification
- Connect change manifests to existing test-impact analysis and task acceptance.
- Require independent code review, test generation/selection, execution results, and evidence before verified completion.
- Keep the existing Stop/TaskCompleted gates authoritative.

### M6 — Pilot and rollout
- Pilot on one representative Nx/Next project.
- Measure hook latency, refresh frequency, stale-artifact rate, test selection precision, failure rate, rework, and developer interruption.
- Compare against the manual baseline.
- Enable by default only after tests and owner review; provide a disable/rollback switch.

## 13. Acceptance criteria

- No duplicate orchestrator, task store, MCP registry, provider router, or usage ledger is introduced.
- Existing PR #150 hook registration and installer ownership remain intact.
- Existing PR #156 MCP compatibility and control-plane contracts remain canonical.
- The MCP registry contains no guessed tool names or schemas.
- Graphify refresh runs at most once per relevant coalesced change set per worktree and verifies artifact freshness.
- Bash/external file changes are covered by a tested watcher or change-manifest mechanism.
- MCP failures, missing tools, timeouts, and stale artifacts are visible and cannot be reported as successful.
- Unrelated files, generated artifacts, secrets, and user settings are not modified.
- Nx/Playwright/browser tests are selected by impact, not run indiscriminately after every edit.
- Concurrent agents cannot race on shared derived artifacts.
- Task completion remains evidence-based and human-controlled for merge/release/deployment.
- Tests cover hook matching, input normalization, idempotency, concurrency, failure paths, installer merging, and rollback.

## 14. Benefits

- **Faster feedback:** cheap checks happen immediately while expensive checks run at meaningful boundaries.
- **Current code intelligence:** Graphify stays synchronized with source changes instead of silently becoming stale.
- **Less wasted compute:** Nx and browser validation run only for affected projects and relevant change categories.
- **More reliable documentation:** documentation and API changes trigger appropriate validation and synchronization.
- **Safer MCP use:** tools run only when their actual contracts, side effects, and failure semantics are known.
- **Better multi-agent coordination:** coalescing, worktree locks, and idempotency prevent duplicate work and derived-artifact races.
- **Auditable engineering:** every automated action has a reason, version, result, and evidence reference.
- **Provider portability:** the same task and evidence contracts can later be consumed by other runtimes without moving policy into Claude-specific prompts.

## 15. Authoritative references

- Claude Code Hooks Reference: https://code.claude.com/docs/en/hooks
- Claude Code MCP: https://code.claude.com/docs/en/mcp
- Claude Code settings: https://code.claude.com/docs/en/settings
- Existing control plane: `docs/ai-native-engineering-control-plane.md`
- Existing MCP runtime readiness: `docs/claude-code-mcp-v2-readiness.md`
- Existing discussion map: `docs/ai-native-discussion-to-implementation-map.md`
- Existing design-first playbook: `docs/design-first-ai-native-engineering-playbook.md`
