# Claude Code Mods: Engineering Adoption and Implementation Guide

**Status:** documentation-only; implementation-agent specification  
**Snapshot:** 2026-12-03  
**Source:** user-supplied subtitle transcript describing nine Claude Code mods  
**Audience:** engineering owner, Claude provider-adapter maintainer, AI Coding Hub / Engineering OS implementers, security reviewers and future implementation agents

> This guide maps the video to the existing AI Native Software Engineering architecture. It does not claim that the listed third-party mods are installed, secure, maintained, compatible with the current runtime, or verified in a live session. The transcript does not provide the original video URL or a complete upstream source/revision for every mod.

## 1. Executive decision

Adopt the useful interaction patterns, not the nine mods as a bundle.

The reusable engineering value is:

1. Make agent activity, task ownership, file changes and verification visible.
2. Show context and usage from authoritative runtime telemetry; distinguish measured values from estimates.
3. Preview high-impact operations while retaining deterministic deny rules and explicit human approval.
4. Let developers inspect a chronological change record without replacing Git as the source of truth.
5. Turn explicit feedback into reviewed, scoped improvement proposals rather than silently editing shared instructions.
6. Keep provider-specific UI as an optional adapter over provider-neutral task, run, event, policy and evidence contracts.

The existing repository already has a task ledger, a Claude Code task-ledger mod, subagent lifecycle capture, a real-time loopback ledger server, cost-aware routing, hook safety controls, browser tooling, governed memory and independent verification. Do not create a second task database, orchestrator, usage ledger, memory store, approval engine or provider router.

**Recommended next step:** validate and improve the existing task-ledger mod in a real supported Claude Code session. After that, prioritize a durable, Git-grounded change replay and a read-only file activity view. Treat the other ideas as optional experiments.

## 2. What a Claude Code mod is

A Claude Code mod is a plugin whose behavior is implemented through a JavaScript/TypeScript function-hook module. It can observe, transform or handle supported runtime events and can draw UI such as panes, prompt bands, buttons and commands.

This is different from the other extension mechanisms:

| Extension | Responsibility | Use it for |
|---|---|---|
| Skill | Reusable procedure and domain guidance | How an agent should perform a task |
| Classic hook | Lifecycle-triggered command/prompt/HTTP action | Deterministic checks and automation |
| MCP server | Typed tools/resources exposed to an agent | Access to an external system or capability |
| Plugin | Package for skills, agents, hooks, MCP and related assets | Distribution and installation |
| Mod | Plugin using function hooks to interact with runtime events and UI | Provider-specific observability and interaction |
| Platform control plane | Canonical policy, task/run state, routing, approvals and evidence | Cross-provider engineering governance |

A mod is not a security sandbox. It executes inside Claude Code with the permissions available to the process. A mod that can read files, run processes, access environment variables or make network requests must be reviewed as executable code with that reach.

The video states that mods require Claude Code 2.1.287 or later. Treat this as a historical minimum, not a current compatibility guarantee. Verify the installed CLI/Desktop build, official documentation, generated type declarations and plugin validation output before building or installing anything. UI behavior may differ across terminal, Desktop Code tab and editor integrations.

## 3. Repository audit and canonical ownership

The following existing capabilities were found on `main` during the audit:

| Concern | Existing repository owner | Status / constraint |
|---|---|---|
| Canonical task and milestone state | `tools/task_ledger.py`, Engineering OS contracts | Implemented offline; the ledger remains authoritative |
| Claude task UI | `providers/claude/mods/task-ledger/` | Mod source exists; live runtime behavior still needs a smoke test |
| Subagent/task lifecycle | Task ledger hooks and subtask records | Implemented; hook payload assumptions and runtime coverage must remain version-tested |
| Cross-provider event ingestion | Ledger event CLI and loopback SSE server | Existing adapter path; use it rather than another event store |
| Destructive-operation controls | Provider hooks, safe-operation policy and credential protections | Existing deterministic protections; UI previews are additional UX only |
| Model, subscription and API usage | Cost-aware routing and usage-event contracts | Keep subscription consumption, API charges and estimates separate |
| Browser testing | Existing Playwright / browser MCP and frontend test workflows | Use existing browser tooling; no embedded browser is required for correctness |
| Knowledge promotion | Brain, memory and skill governance | Suggestions require review, provenance and scope |
| Verification and completion | Review Loop, evidence contracts and independent verifier | UI state never proves task completion |

Relevant merged work inspected:

- PR #180: hook self-test and debugging guide.
- PR #221: credential-path protection and secret-scan hooks.
- PR #224: task ledger, status line, side pane, command and export.
- PR #226: subagent/subtask capture, status display and export.
- PR #199: third-party Claude capability adoption policy.
- PR #192: integrated engineering implementation sequence.

The current task-ledger mod reads the ledger and renders a read-only pane. Its source explicitly says it has not been run inside Claude Code. The merged PR's plugin validation and unit tests are not a substitute for a live session smoke test. PR #226 also records that its hook fields were checked against documentation, not captured from a live session. Preserve those evidence limits.

## 4. Nine video features mapped to the platform

| # | Video feature | Engineering value | Existing owner / gap | Decision |
|---:|---|---|---|---|
| 1 | Savvy Progress | Show agents, models, progress, duration and usage | Task ledger already captures subagents and renders current work; model/usage attribution and live runtime proof need validation | Reuse ledger; extend only with verified fields |
| 2 | Claude Skins | Improve visual readability | Provider UI preference only; no engineering control-plane gap | Optional, lowest priority |
| 3 | You Should Know | Surface important risks, costs and required actions hidden in long responses | Policy/evidence contracts and independent review exist; contextual alert aggregation is not a canonical subsystem | Add deterministic alert summaries first; optional LLM summarizer only when needed |
| 4 | File Tree | Show files read/edited/created and current change state | Worktree ownership and Git diffs exist; a unified live activity view is incomplete | Optional read-only Claude adapter; do not make it the file-state authority |
| 5 | Cache Tax | Warn about context/cache usage and expensive turns | Usage-event and routing foundations exist; cache-specific data and pricing may not be exposed for every billing mode | Add measured context diagnostics; defer cache warm-up and pricing automation |
| 6 | Blast Radius | Preview affected files/branches before risky commands | Deterministic deny hooks and approval policy exist; impact previews can improve operator understanding | Add previews as defense-in-depth; never replace hard controls |
| 7 | Reflect | Convert corrections into reusable rules | Brain/skill governance exists; a feedback proposal inbox can improve the promotion workflow | Capture proposals; require owner review before promotion |
| 8 | Terminal Browser | Review local web output and PRs without switching windows | Playwright, browser MCP and provider browser tooling already exist | Use current browser tools; embedded terminal browser is optional UX |
| 9 | Replay Theater | Review the sequence of edits from an agent turn | Git diff, task evidence and ledger history exist; a turn-scoped replay UI is a possible gap | Build only as a read-only projection of actual file-change evidence |

### 4.1 Agent progress and model visibility

Extend the current ledger view only with fields that can be observed from the active provider/runtime:

- task ID and owner;
- agent/subagent identity and role;
- provider and actual model ID (not only the requested model);
- lifecycle state and timestamps;
- current worktree and declared file scope;
- verification state and links to evidence;
- provider-reported token/usage fields where available.

Do not infer percentage complete from elapsed time or animated UI. A task's progress percentage must come from accepted work items or explicit task state. Keep model-reported estimates visibly labeled as estimates.

The UI is a projection. Engineering OS remains the task authority, and Hub/run contracts remain the execution authority.

### 4.2 Context and cost diagnostics

Provide one compact view that distinguishes:

- context-window occupancy and compaction state;
- input/output tokens;
- cache-read and cache-write tokens when the provider exposes them;
- subscription allowance/consumption reported by the provider;
- API-metered charges reported by the provider;
- estimated API-equivalent cost, with a dated price source and confidence;
- unavailable or unknown fields.

Do not treat a subscription as an API credit balance. Do not claim that a cache becomes cold after a universal one-hour interval. Cache TTL, cache billing, model behavior and reporting differ by provider, model and billing mode. The video's cache-warming behavior can keep a process/session active and consume usage; it must not be enabled by default. Any keep-warm mechanism requires an explicit opt-in, a maximum duration, a budget ceiling, cancellation and a clear display of expected usage.

### 4.3 Risk previews and blast radius

A preview can show the files, uncommitted changes, branches, migrations or other resources that a command is expected to affect. It is not a permission boundary.

Required rules:

1. Hard-deny policy remains authoritative and cannot be bypassed by a Proceed button.
2. A preview must be generated using a non-mutating dry run or a trusted domain-specific planner.
3. If impact cannot be determined confidently, display **unknown impact** and block or escalate according to the existing policy; never display an empty list as proof of no impact.
4. Bind approval to the exact command/action payload, repository/worktree, base revision, preview result and expiry. Any change invalidates approval.
5. Commands with side effects outside the inspected worktree (network, package lifecycle scripts, subprocesses, migrations, cloud resources) need separate controls.
6. Keep the existing human approval requirements for destructive operations, pushes, merges, releases and deployments.

A shell parser or a visual preview cannot reliably model every shell expression, script, alias, subprocess or application-specific migration. Use OS/container isolation and least privilege for actual enforcement.

### 4.4 File activity and replay

A future file activity view may show read/write/create/delete attempts, but distinguish attempted tool calls from successful filesystem changes.

For every event, preserve where available:

- task/run/attempt and worktree identifiers;
- provider and agent identity;
- tool name and event type;
- normalized repository-relative path;
- timestamp and outcome (requested, approved, denied, succeeded, failed, unknown);
- resulting Git status or diff reference;
- verification evidence reference.

Do not store complete file contents, prompts, environment variables, secrets or unrestricted tool outputs in the event stream.

Replay should be read-only and derived from actual changes. Git diff and committed history remain authoritative. A provider mod's in-memory replay is a convenience view, not a durable audit record; it may disappear on restart and may record a tool call even when the call is denied or fails.

### 4.5 Feedback-to-policy promotion

A feedback capture workflow should create a proposal, not write directly to `AGENTS.md`, `CLAUDE.md`, skills or Brain memory.

A proposal must include:

- exact correction or observed failure;
- source task/run and evidence reference;
- proposed scope: personal, project, provider or generic template;
- rationale and expected behavior change;
- positive and negative activation examples;
- potential conflict with existing rules;
- author/reviewer and decision state.

Promotion rules:

- Personal preferences stay in personal configuration.
- Project conventions stay in the Project Brain or project instructions.
- Generic rules enter the reusable template only when they are broadly applicable and approved.
- Skill changes require registry/manifest updates and evaluation cases.
- Never store credentials, sensitive data, one-off conversational content or unverified assumptions.
- Rejected proposals remain rejected; they must not be retried automatically.

## 5. Architecture and event flow

Use the existing provider-neutral event and task contracts. The Claude mod is a UI/event adapter:

```text
Claude Code runtime
  └─ function-hook adapter (optional)
       ├─ observe lifecycle/tool/file events
       ├─ render task, activity and warning views
       ├─ request explicit operator decisions where supported
       └─ emit minimized, normalized events
             ↓
Existing local companion / event outbox
             ↓
Existing Engineering OS task + AI Coding Hub run authorities
             ↓
Existing audit, usage, approval and evidence records
             ↓
Read-only UI projections (Claude pane, local web UI, shared dashboard)
```

Rules:

- Do not let a Claude mod write canonical task state directly.
- Route event writes through the existing ledger/companion contract.
- Preserve event provenance and idempotency; tolerate duplicate, delayed, missing and out-of-order events.
- Keep local-only operation useful when the Hub is unavailable.
- Use the existing loopback SSE ledger view where it meets the need; do not create another local server or event database.
- Provider adapters must report unsupported fields as unavailable rather than synthesizing them.
- Other providers can project the same task/run data through their own UI, CLI or dashboard adapters. Do not force them to implement Claude's function-hook API.

## 6. Security, privacy and operational requirements

Claude Mods run with the privileges of Claude Code. Before any install or custom mod enablement:

- pin the source repository and commit/release;
- inspect the complete source, manifest, hook registration and dependencies;
- run `claude plugin validate <path>` with the target runtime;
- inspect all filesystem, process, environment, settings and network access;
- check license, maintainer activity, release history and open security issues;
- test in a disposable repository/worktree with synthetic data;
- verify the plugin can be disabled and removed without changing project settings unexpectedly;
- test behavior when events are missing, malformed, duplicated or delayed;
- verify that failure of a UI mod does not disable deterministic safety hooks or block normal development.

Default to metadata-only capture. Redact paths outside the approved workspace and never transmit prompts, source contents, secrets or personal Brain data to a third-party mod service. A mod's permission preview or static scanner is not a security audit.

## 7. Adoption decisions for the nine mods

| Mod | Recommendation | Reason / prerequisite |
|---|---|---|
| Savvy Progress | Evaluate as a comparison, do not install by default | Existing ledger already owns progress. Compare its agent/model attribution and task mapping with the existing pane; reject duplicate task state and unverified cost estimates |
| Claude Skins | Defer | Cosmetic and not an engineering bottleneck |
| You Should Know | Defer; prototype deterministic notices first | A side agent adds model usage and may surface unsupported claims. Alerts should link to policy/evidence sources |
| File Tree | Evaluate in a disposable worktree | Inspect shell/process/file access and confirm it is read-only. Compare with built-in diff and existing ledger |
| Cache Tax | Do not enable keep-warm by default | Validate cache telemetry and billing mode; no universal cache-expiry or subscription-cost assumption |
| Blast Radius | Review upstream as an optional UX adapter | Existing hooks remain the hard guard. Verify dry-run correctness, fail-closed behavior and payload-bound approval |
| Reflect | Reuse the idea, not automatic writes | Implement proposal capture through governed knowledge promotion; never auto-edit shared rules |
| Terminal Browser | No new install required for baseline | Use existing Playwright/browser MCP and provider browser support; embedded browser is optional convenience |
| Replay Theater | Evaluate after file-event evidence is reliable | Use Git-grounded diffs and explicit outcome states; do not rely on in-memory tool-call history |

The transcript does not establish that all nine mods come from one publisher or marketplace. Do not install them using a guessed marketplace command. Identify the exact upstream repository, owner, revision, license and install scope for each candidate first.

## 8. Skills, languages and provider portability

No new programming-language skill is justified by this video. The subject is a Claude Code plugin/runtime capability, not a new application language or framework.

The repository already has a reusable skill registry and relevant capabilities for frontend, backend, polyglot engineering, Python, Java, React, Laravel, NestJS, Hono/Bun, performance, real-time interfaces and agent orchestration. Keep language/framework support in the existing technology catalog, discovery skill and polyglot playbooks.

For custom Claude mods:

- JavaScript/TypeScript is the provider-specific implementation surface.
- The existing `providers/claude/mods/task-ledger/` TSX module is the local reference implementation.
- Node-based view-model tests are already present.
- Use Anthropic's built-in plugin-authoring capability when available in the target Claude Code runtime; verify its presence rather than vendoring a duplicate authoring skill.
- Keep the data contract, event normalization, task semantics and policy provider-neutral.
- Do not add a generic `claude-mods` skill to every project. Load provider-specific authoring guidance only when implementing or maintaining a Claude mod.

## 9. Future implementation sequence

This sequence is subordinate to the existing platform roadmap and open PRs. It does not introduce a new phase counter.

| Phase | Work | Reuse | Exit criteria |
|---:|---|---|---|
| 0 | Re-audit main, open PRs, runtime version and mod API | Conversation-to-repository preflight; existing capability registry | Exact owner, version and non-duplicate scope documented |
| 1 | Live-test current task-ledger mod | Existing mod, ledger, hook self-test and CI | Validated plugin opens in supported CLI; pane refresh/close works; missing ledger and malformed data fail safely |
| 2 | Improve provider-neutral event completeness | Ledger event contract, outbox, Hub run/event contracts | Agent, task, worktree, provider/model and outcome fields are accurate or explicitly unavailable |
| 3 | Add file activity projection | Existing tool-event capture, Git status/diff and evidence contracts | Attempted vs successful operations are distinguished; no file contents/secrets are persisted |
| 4 | Add Git-grounded replay UI | Existing diff/history and task/run identifiers | Each replay step links to a real change; denied/failed calls are not presented as successful edits |
| 5 | Add context/usage diagnostics | Existing usage schemas, provider adapters and routing | Measured vs estimated values and subscription vs API billing are clearly separated |
| 6 | Add feedback proposal workflow | Existing Brain promotion and skill evaluation | No automatic policy write; scope, provenance, review and tests are required |
| 7 | Evaluate optional third-party mods | Third-party adoption policy | A candidate passes source, license, permissions, compatibility, security and measured-benefit review |

Do not start a later phase because its document exists. Check dependencies, open PRs, live runtime evidence and explicit approval first.

## 10. Testing and acceptance criteria

A future implementation is accepted only when:

- the task ledger remains the only task-state authority;
- provider/model identity and actual usage are grounded in runtime evidence;
- the mod is compatible with a recorded Claude Code version and installation scope;
- `claude plugin validate` succeeds and mod-specific tests pass;
- a live smoke test covers normal use, malformed/missing state, refresh, close, cancellation and plugin disablement;
- deterministic security hooks continue to operate if the UI mod fails or is disabled;
- risk previews never override hard-deny policy and approval is bound to the exact action;
- file activity distinguishes attempted, denied, failed and successful operations;
- replay is derived from actual diffs and does not claim a denied/failed operation changed files;
- context and cost displays separate provider-reported values, estimates and unknowns;
- subscription usage is never reported as API charges;
- feedback only creates proposals until a human approves promotion;
- no secrets, prompts, unrestricted source contents or private Brain data enter telemetry;
- other providers can use the underlying contracts without adopting Claude Mods;
- tests, validation commands, runtime version and observed results are recorded honestly.

Suggested validation commands, after inspecting the current runtime and repository scripts:

```bash
claude --version
claude plugin validate providers/claude/mods/task-ledger
node --test tests/providers/mods/task-ledger-view.test.ts
python3 -m unittest tests/platform/test_task_ledger.py
python3 tools/hook_selftest.py
```

The commands above are a future-agent checklist. They were not executed as part of this documentation change.

## 11. Risks and rollback

| Risk | Mitigation |
|---|---|
| Mod executes with broad process permissions | Source audit, least privilege, disposable worktree, disable/removal test |
| Runtime API changes | Pin tested versions, generated types, compatibility matrix and smoke tests |
| UI conflicts between mods | Limit prompt-band ownership; prefer a single consolidated pane |
| Duplicate state or misleading progress | Read canonical ledger; derive progress from accepted task state |
| False cost estimates | Label source/basis; preserve unknown values |
| Destructive preview misses effects | Keep hard policy and OS isolation; fail closed when impact is unknown |
| Sensitive event capture | Metadata-only, workspace scoping, redaction and retention policy |
| Automatic feedback corrupts shared policy | Proposal inbox and human review |

Rollback: disable the individual plugin, revert its scoped configuration change, and return to the existing ledger/status-line workflow. Do not remove the canonical ledger, task hooks or security controls as part of mod rollback. If a custom mod changes files or external state, follow the owning subsystem's rollback procedure.

## 12. Sources and further reading

- [Anthropic: Customize Claude Code with mods](https://claude.com/resources/articles/claude-code-mods)
- [Anthropic DevRel Claude Code playground — mods](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods)
- [Anthropic DevRel playground usage and support disclaimer](https://github.com/anthropics/claude-code-playground)
- [Replay Theater example and limitations](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/replay-theater)
- [Blast Radius example and limitations](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/blast-radius)
- [Claude Code plugin documentation](https://docs.anthropic.com/en/docs/claude-code/plugins)

External examples are references, not trusted dependencies or platform standards. Re-check source, version, license and runtime behavior at implementation time.
