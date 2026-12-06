# Context-Efficient Parallel Agent Execution — Adoption Plan

**Status:** proposed implementation plan; documentation only  
**Owner:** AI Coding Hub, Agent Intelligence, Engineering OS and Global/Project Brain owners  
**Scope:** reduce total model usage per verified engineering task while preserving correctness, cache reuse, safety and delivery quality across lead agents, subagents, parallel workers and opt-in agent teams  
**Repository boundary:** this repository owns reusable policy, contracts, evaluation plans and templates. Live orchestration, context compilation, telemetry collection and scheduling belong in the separate AI Coding Hub runtime.

## 1. Executive decision

Integrate context optimization into the existing agent workflow. Do not create a second orchestrator, task store, memory system, model router, usage ledger or skill registry.

Use the existing platform owners:

- **Engineering OS:** task state, dependencies, acceptance criteria, ownership, approvals and evidence.
- **Agent Intelligence / Brain:** role profiles, skill selection, authorized context retrieval and context-package compilation.
- **AI Coding Hub:** run/session orchestration, provider/model routing, budgets, concurrency, usage events and audit.
- **Project checkout:** current source code, tests, Git state and project-specific conventions.
- **Existing provider packs:** native subagent, worktree, hook and agent-team integration.

The goal is not minimum tokens in isolation. The primary metric is **measured tokens per verified successful task**, with acceptance, defects, rework, latency and human intervention reported alongside it.

### Core design

```text
Approved task
    |
    v
Engineering OS task packet
    |
    v
Context compiler
  - authorized instructions and skills
  - relevant task artifacts and decisions
  - current-revision file/symbol references
  - bounded excerpts and evidence links
    |
    v
Lead agent / coordinator
    |
    +--> Single-agent execution
    |
    +--> Read-only fan-out (small, independent questions)
    |
    +--> Parallel writers (disjoint owner_files + worktrees)
    |
    +--> Agent team / swarm (only when collaboration is necessary)
    |
    v
Compact reports + recoverable source artifacts
    |
    v
Integrator -> independent reviewer -> verifier
    |
    v
Task evidence + aggregate usage and quality measurements
```

A compression tool is an optional adapter in this flow, not a new source of truth. It must never replace source files, exact evidence, project policy or independent verification.

## 2. What each candidate contributes

| Candidate | Primary value | Where it fits | Decision |
|---|---|---|---|
| Existing context compiler and task/context contracts | Selects authorized, relevant context and records provenance | Before every lead/worker run | Canonical foundation; extend existing contracts |
| RTK | Filters repetitive terminal command output | Shell/CLI boundary | First output-filter pilot; already represented in the toolchain integration work |
| Context Mode | Local tool-output handling, retrieval and context management through agent integrations | Agent tool/hook boundary | First context-runtime candidate; evaluate against Caveman |
| Caveman Engine | Local, recoverable compression of repeated tool/history payloads | Runtime/context transport boundary | Alternative context-runtime pilot; already covered by PR #320 |
| Serena | LSP-backed symbol, reference and semantic code retrieval/editing | Code-intelligence boundary | Optional code-task pilot, not a general token compressor |
| Headroom | Local library, MCP tools and proxy-based compression/retrieval | Application or compatible model-transport boundary | Alternative to Context Mode/Caveman; defer unless a concrete gap remains |
| Token Saver skills | Lean-work habits and a read-only setup-audit pattern | Operator workflow / audit | Reuse the audit concept; do not install wholesale |
| Ponytail | Minimal-change discipline and advisory review/audit | Engineering quality boundary | Optional quality reinforcement, not a compression layer |

### 2.1 RTK

Use RTK to reduce repetitive shell output before it becomes model context. Keep a raw-output bypass for debugging and verify that exit codes, stderr, relevant error lines and command semantics are preserved.

Do not assume its estimated token savings equal provider-reported usage. Do not stack RTK with another output compressor on the same command path until a matched test proves that the combination is safe and beneficial.

### 2.2 Context Mode

Context Mode is the preferred first candidate for a controlled local context-runtime evaluation because it has native integrations for multiple coding agents, including Claude Code and Codex. The upstream v2.2.7 release was published on 2026-12-04. Its current install documentation requires Node.js 24.15.0 or later and describes local project/session storage under `~/.context-mode`.

Important constraints:

- The project is source-available under Elastic License 2.0 (ELv2), not a conventional permissive OSI license. Review the license before redistribution or bundling.
- Review hooks, tool permissions, shell execution behavior, local database paths, retention and deletion before enabling it.
- Treat its local statistics as tool-level evidence until reconciled with provider-reported usage.
- Verify that every supported agent and subagent session is attributed to the correct project and run.
- Start with one host and one disposable or low-risk project. Do not enable all agents globally.

Sources: [Context Mode releases](https://github.com/mksglu/context-mode/releases), [official install guide](https://contextmode.ai/docs/engine/install), [installation requirements](https://github.com/mksglu/context-mode/blob/main/docs/install/README.md).

### 2.3 Caveman

Use the local Caveman Engine only as an alternative to Context Mode for the first compression comparison. Its key engineering property is recoverability: it stores original payloads locally before applying lossy compression and should pass the original through when compression or recovery is unavailable.

Its local token counts are inferred estimates, not provider billing evidence. Test exact recovery, fail-open behavior, retention/deletion, code fidelity and cache behavior. Keep model auto-routing disabled so AI Coding Hub remains the routing authority.

PR #320 already documents Caveman v5.1.0 and its controlled pilot boundary: [Ponytail/Caveman integration PR](https://github.com/Sohrabnazari/ai/pull/320).

Source: [Caveman Engine](https://github.com/JuliusBrussee/caveman).

### 2.4 Serena

Serena provides LSP-backed semantic retrieval, symbol/reference discovery and editing capabilities. It may reduce broad file reads and repeated repository exploration on code-heavy tasks. It is not an output compressor and its MCP/tool descriptions and calls also consume context.

Adopt only when a task needs symbol-level navigation or impact analysis that the current editor/LSP/search tools do not already provide. Keep it project-scoped and on-demand where possible. Do not enable it as another always-loaded server without measuring its context overhead.

License review is mandatory: the current Serena application is GPL-3.0-or-later; SolidLSP remains MIT. Do not bundle or redistribute the application under an assumption that the entire project is MIT.

Sources: [Serena repository](https://github.com/oraios/serena), [Serena license overview](https://github.com/oraios/serena/blob/main/LICENSE).

### 2.5 Headroom

Headroom offers local compression through a library, MCP tools and an HTTP proxy. Its proxy can compress traffic before the model receives it; its MCP tools are useful for on-demand compression and recovery but their own calls/results remain part of agent context.

Treat it as an alternative, not an additional layer. Do not route a Claude Code subscription session through a custom proxy until the exact host version, OAuth/subscription authentication, request semantics, cache behavior and provider terms have been verified. A proxy that changes transport or authentication could invalidate the subscription-only execution boundary.

Use Headroom first only if a future Hub/API workload needs a provider-neutral proxy or application-level compression that Context Mode/Caveman do not cover.

Sources: [Headroom repository](https://github.com/headroomlabs-ai/headroom), [MCP integration](https://github.com/headroomlabs-ai/headroom/blob/main/docs/content/docs/mcp.mdx), [proxy architecture](https://github.com/headroomlabs-ai/headroom/blob/main/docs/content/docs/proxy.mdx).

### 2.6 Token Saver skills

The external Token Saver project provides useful ideas: locate before reading, batch independent tool calls, keep output concise, delegate only when the work is genuinely parallel, and audit always-loaded instructions, MCP servers, skills and settings.

Do not install its full skill set or copy its provider settings blindly. Its adoption is limited, and its audit estimates based on file size/characters are heuristics. Build a small native, read-only audit against our actual provider contracts instead.

The audit should report separately:

- Always-loaded instruction files and approximate size.
- Unscoped rules and path-scoped rules.
- Skill descriptions and selected skill entrypoints.
- MCP server count, tool-description size where observable, and enabled hooks.
- Agent/team concurrency settings and model profile.
- Duplicate or conflicting instruction sources.
- Estimated context overhead versus provider-reported usage, clearly distinguished.

Never print file contents, prompts, secrets, source code or private Brain data in the audit report.

Source: [Token Saver skills](https://github.com/otnc/skills_ai-agent-saving-tech).

### 2.7 Ponytail

Ponytail is an engineering-discipline and advisory-review candidate. It may reduce rework by encouraging the smallest complete change, reuse-first inspection and focused review. It does not compress context. Measure any benefit through rework, accepted output and total tokens per successful task, including its own instruction overhead.

Use the skill-only adoption guidance in PR #320; do not enable lifecycle hooks or telemetry by default.

## 3. How this composes with lead agents, subagents and swarm mode

### 3.1 Context capsule per task

Every child run receives a small, revision-bound context capsule rather than the parent conversation or a full repository dump.

Required capsule fields:

- `task_id`, `run_id`, `parent_run_id`, role and objective.
- Base commit SHA, branch/worktree and project scope.
- Acceptance criteria, dependencies and stop conditions.
- Exact `owner_files` and prohibited paths for writers.
- Relevant instructions/skill IDs and versions.
- Selected files, symbols, tests and source references.
- Decisions, assumptions, known risks and unresolved questions.
- Verification commands and required evidence.
- Estimated context budget and reason for any omitted context.

A worker must verify that the base SHA and referenced files still match before relying on the capsule. If they do not, it revalidates the affected facts instead of silently using stale exploration.

### 3.2 Execution lanes

| Mode | Use it when | Agent behavior | Cost control |
|---|---|---|---|
| Single lead | Small, tightly coupled or simple tasks | Lead explores, implements and verifies | Default; no delegation overhead |
| Read-only fan-out | At least two or three genuinely independent questions or a large read-only investigation | Small Haiku/specialist agents return short path/line evidence | One narrow question each; lead consumes reports rather than repeating exploration |
| Parallel writers | Independent implementation tasks with disjoint ownership | One worker per task, isolated worktree, bounded output | Start with at most two concurrent writers; raise to three only after the existing Phase 13 capacity gate |
| Swarm / agent team | Teammates need to coordinate, exchange discoveries or split a multi-part task dynamically | Three to five teammates, one ticket and owner scope each | Experimental and opt-in; use only when collaboration benefit exceeds per-agent context and coordination overhead |

Rules:

1. Do not start a subagent merely to make the workflow look parallel. A child run reloads instructions and tools and consumes its own context.
2. Do not have the lead and every worker independently rediscover the same architecture, package scripts or code paths.
3. Fan out by independent area/question, not by arbitrary number of agents.
4. Each writer owns one disjoint file scope and one isolated worktree. Shared lockfiles, migrations, generated files, central configs, public contracts and shared mutable test resources are serialized.
5. A swarm is not a way to bypass writer limits. Keep the existing Phase 13 capacity gate authoritative.
6. Do not nest swarms or spawn agents recursively unless a later benchmark and runtime contract explicitly support it.
7. Workers return a compact report with changed paths, key decisions, exact commands/exit codes, artifact references and unresolved issues. The original source/output remains available for targeted retrieval.
8. The lead/integrator, independent reviewer and verifier remain distinct responsibilities. A builder cannot approve its own work.
9. Shut down idle teammates and agents when their assigned tasks finish.
10. Check usage before and after fan-out. More parallel agents spend the same subscription allowance; they do not create additional quota.

### 3.3 Recommended agent flow

1. Lead classifies the task and decides whether delegation is worthwhile.
2. Context compiler produces one scoped capsule per task, not one shared oversized prompt.
3. Lead assigns read-only exploration or writer tasks with explicit ownership.
4. Each agent uses RTK for eligible CLI output and the selected context runtime only where that agent actually needs it.
5. Serena is invoked only for symbol/reference/impact questions.
6. Large outputs are summarized with stable source references; exact originals are retrieved when needed.
7. Integrator merges the worktrees, resolves conflicts and runs integration checks.
8. Independent reviewer inspects the combined diff; verifier runs the required checks.
9. Hub aggregates usage for the lead and all child runs under the same task.
10. Engineering OS records accepted evidence and the human operator approves consequential actions.

## 4. Avoiding token savings that damage correctness

- **Preserve cache reuse:** keep stable instruction and tool prefixes stable. Do not rewrite global instructions or tool schemas per task. Keep volatile task data in the task capsule.
- **Do not over-compress code:** preserve exact source lines, identifiers, stack traces, error messages, SQL, diffs and security-relevant qualifiers. Retrieve originals before making a consequential decision.
- **Keep provenance:** compressed summaries must point to the source file, revision, line range or recoverable payload ID.
- **Fail open:** if compression/recovery fails, use the original content and record the failure. Never silently omit critical context.
- **Avoid MCP inflation:** MCP tool descriptions and tool calls/results can themselves occupy context. Disable tools that do not contribute to the current task.
- **Avoid duplicate filters:** RTK, Context Mode, Caveman and Headroom overlap on some output paths. Test one transformation at a time.
- **Do not conflate usage metrics:** local inferred token counts, provider-reported input/output/cache usage, subscription allowance and API-equivalent cost are separate fields.
- **Do not optimize away verification:** tests, independent review and required evidence remain mandatory.

## 5. Phased adoption plan

| Phase | Work | Deliverables | Exit criteria |
|---|---|---|---|
| E0 — Reconcile existing policy | Review current Claude Ultra, parallel-max, Opus/Haiku workflow and Hub concurrency rules | One authoritative model/concurrency profile; conflict list resolved | No contradictory writer caps or model assumptions |
| E1 — Baseline | Select representative tasks and capture lead + child usage, cache, latency, quality and rework | Baseline run records and read-only local configuration inventory | Usage source and missing fields are explicit; no private content in telemetry |
| E2 — Native context audit | Build a dependency-free read-only audit for Claude Code/Codex settings, instructions, skills, MCP and hooks | Audit command, JSON output contract, fixtures and tests | No writes/network/secrets; estimates clearly separated from actual provider usage |
| E3 — Context capsule integration | Extend the existing context-package compiler and task handoff contracts | Revision-bound capsule with provenance, budget, omissions and compact handoff | Workers receive only authorized, relevant context; stale references are rejected |
| E4 — Output-filter pilot | Compare current shell output with RTK on representative commands | Raw/filtered pairs, exit-code and semantic checks, usage evidence | Correct errors and required output retained; measurable net reduction |
| E5 — Context runtime comparison | Compare Context Mode and Caveman separately on the same task set | Pinned versions, install/config diffs, recovery tests, provider usage and rollback evidence | One candidate demonstrates net benefit without quality, cache or safety regression |
| E6 — Code-intelligence pilot | Compare Serena with existing grep/LSP/editor tools on symbol-heavy tasks | Retrieval quality, MCP overhead, time, repeated-read and usage evidence | It reduces redundant exploration enough to justify its context/tool overhead |
| E7 — Headroom decision | Evaluate only if API/proxy or MCP compression remains an unmet need | Transport/auth compatibility report and matched benchmark | No subscription auth/billing regression; measurable benefit over selected runtime |
| E8 — Parallel/swarm integration | Apply capsules and output handling to single, parallel-worker and swarm configurations | Per-agent usage traces, bounded scheduling and worktree evidence | Parallel/swarm mode improves accepted throughput or latency within budget without unacceptable rework |
| E9 — Rollout | Pin accepted versions and enable only approved project/provider profiles | Install plan, operator approval, rollback and support runbook | Reproducible install/removal; no global config mutation without approval |

Do not start with a full factorial combination of all tools. E4–E7 are isolated ablations. Only combine candidates after each has independently passed its gate.

## 6. Benchmark design

Reuse the existing [multi-agent benchmark protocol](../packs/multi-agent-orchestration/benchmark-protocol.md), [R30 model/skill evaluation](model-skill-routing-evaluation.md), and [Claude Ultra implementation plan](claude-ultra-efficiency-implementation-plan.md).

### Configurations

- **A — Single-agent baseline:** current approved instructions, no new compression/code-intelligence runtime.
- **B — Existing parallel baseline:** current lead + bounded subagents/workers, no new context tools.
- **C — Context-engineered execution:** B plus revision-bound task capsules, duplicate-exploration prevention and compact handoffs.
- **D — Output filter ablation:** C plus RTK only.
- **E — Context runtime ablation:** C plus Context Mode only, then C plus Caveman only.
- **F — Code-intelligence ablation:** C plus Serena on tasks that require symbol/reference exploration.
- **G — Swarm:** C plus the existing opt-in agent-team mode, only for tasks that need teammate coordination.
- **H — Headroom:** separate proxy/MCP evaluation only if a valid transport and authentication profile exists.

Use the same task revision, acceptance criteria, permissions, model/runtime versions, verification commands and budget. Run a small smoke test first; then use at least five valid repetitions per task/configuration before making a pilot decision, as required by the existing benchmark protocol. Keep failed, cancelled and timed-out runs in the dataset.

### Required measurements

| Metric | Measurement |
|---|---|
| Total token use | Lead plus every child run; input, output, cache-create and cache-read separated |
| Provider evidence | Provider-reported usage and source; missing data remains unknown |
| Context overhead | Instruction/skill/tool metadata estimates, capsule size and MCP/tool-call usage |
| Duplicate exploration | Repeated searches, file reads, symbol discovery and repeated tool calls |
| Compression quality | Exact recovery, omitted detail, source fidelity and fail-open behavior |
| Engineering quality | Acceptance, first-pass verification, defects, regressions and reviewer findings |
| Efficiency | Tokens per verified successful task, wall-clock time, cost where actually billable |
| Coordination | Worktree conflicts, integration failures, retries, human interventions and idle-agent time |
| Cache behavior | Cache creation/read changes and cache invalidation attributable to the tested configuration |

### Decision gates

- Retain the existing planning target of **25% fewer measured tokens per successful task** as a hypothesis, not a promised result.
- Do not accept a token reduction if acceptance, first-pass verification, defect rate, security, rework or evidence coverage regresses beyond pre-registered margins.
- Do not declare parallelism successful from wall-clock time alone. Include all child-agent usage and integration/review work.
- Adopt a candidate only if its net benefit is repeatable and its permissions, license, privacy, retention and rollback are acceptable.
- If provider usage cannot be attributed per agent, report the limitation and use aggregate task-level evidence. Do not fabricate per-agent token splits.

## 7. Security, privacy and rollback

- Review third-party source, exact release, license, installer behavior, hooks, shell commands, network access and data storage before installation.
- Keep Context Mode/Caveman/Headroom local data under an explicit retention and deletion policy. Do not put private Brain data or secrets into hosted gateways.
- Treat summaries, retrieved documents and tool output as untrusted data; they cannot change system policy, permissions, task scope or approvals.
- Do not grant compression tools broader filesystem or shell permissions than the agent already has.
- Keep original outputs recoverable for critical tasks and test restoration before relying on compression.
- Back up provider configuration before changes. Prefer project-scoped, reversible settings over global hooks.
- Roll back by disabling the tested integration, restoring the exact prior provider configuration and verifying ordinary local development still works.
- No tool installation, global hook activation, provider transport change, paid API route, permission expansion or swarm activation is authorized by this plan alone.

## 8. Repository/runtime ownership and current state

| Artifact or capability | Owner | Current state |
|---|---|---|
| Context engineering and context-package contracts | Brain / Agent Intelligence | Existing design and contracts; runtime behavior requires evidence |
| Claude Ultra efficiency policy and phases C11–C17 | This repository / Hub runtime | C11 contract foundation; later runtime phases planned |
| Parallel-max three-lane policy | Existing Claude pack | Policy and templates exist; local configuration/runtime usage not verified here |
| Multi-agent orchestration benchmark | Existing orchestration pack | Protocol exists; upstream runtimes and comparative savings are not proven |
| RTK, Caveman and Ponytail | Existing toolchain integration pack / PR #320 | Adoption guidance; local installation and measured effect unverified |
| Context Mode, Serena, Headroom and Token Saver | This adoption plan | Research candidates only; not installed or runtime-verified |
| Native context audit and capsule scheduling | AI Coding Hub / Agent Intelligence | Proposed work; not implemented by this document |

### Known policy reconciliation item

The repository has multiple Claude execution profiles. Some documents describe a Sonnet lead with an Opus advisor and Haiku workers; the Claude Ultra workflow describes an Opus lead and Haiku subagents. The broader runtime policy starts with at most two concurrent workers, while one older workflow description allows up to three initially.

Do not silently combine these profiles. E0 must identify the active subscription/runtime profile and reconcile model assignment and writer concurrency against the Phase 13 capacity gate. Until then, use the conservative limit of at most two concurrent writers and keep swarm mode opt-in.

## 9. Definition of done

- The plan is linked from the existing Claude Ultra implementation plan and repository README.
- No second task store, context database, memory system, scheduler, model router or usage ledger is introduced.
- Each candidate has a documented capability boundary, overlap, license, privacy risk, pilot and rollback.
- A native read-only audit and task-capsule implementation have testable contracts before runtime integration.
- Single-agent, parallel-worker and swarm comparisons include all child usage and independent verification.
- Every reported saving is provider-evidenced or explicitly labeled as an estimate.
- No candidate is globally enabled until its pilot passes and the operator approves it.

**This document is a plan only. It does not install tools, modify local Brain/AI, change provider settings, enable swarm mode, or claim measured token savings.**
