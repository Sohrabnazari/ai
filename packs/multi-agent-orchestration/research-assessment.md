# Agent Teams AI — research assessment

**Assessment snapshot:** 2026-11-29  
**Upstream:** [777genius/agent-teams-ai](https://github.com/777genius/agent-teams-ai)

## What it is

Agent Teams AI is an Electron desktop orchestration application for organizing multiple coding agents into teams. It coordinates existing coding runtimes rather than replacing their underlying model/code-generation engines. The reviewed documentation describes integrations for Claude Code, Codex, OpenCode, Cursor, and other runtimes.

Its main concepts include team/role organization, task assignment and dependencies, agent-to-agent messaging, cross-team coordination, Kanban-style task tracking, peer review and diff approval, optional Git worktree isolation, scheduled agents, and token/cost visibility.

**Architectural fit:** treat it as a candidate orchestration/control interface above existing coding runtimes. In this repository, reusable role contracts and benchmark procedures belong in a capability pack. Runtime sessions, durable orchestration state, secrets, and worker services remain the responsibility of the separate AI Coding Hub / Engineering OS architecture.

## Evidence: distinguish claims from measurements

### Upstream collaboration comparison

The upstream desktop comparison document describes qualitative, documentation-based comparisons of collaboration capabilities. It is not a controlled benchmark in which each competitor was run against the same coding tasks. Treat its ratings as editorial research, not measured productivity, latency, or cost results.

### OpenCode Model Gauntlet

The upstream [OpenCode Model Gauntlet report](https://github.com/777genius/agent-teams-ai/blob/main/docs/research/opencode-model-gauntlet-results.md) describes integration tests of communication and orchestration behavior through the OpenCode Agent Teams path. The scenarios include runtime bootstrap, user-to-agent messages, agent-to-agent messages, chained relay, near-concurrent delivery, task-reference preservation, transcript cleanliness, duplicate-response prevention, and latency.

The report documents a recommendation gate requiring at least three successful runs, average score of at least 90, consistency of at least 85, and zero hard, provider-infrastructure, or harness failures.

| Model in report | Successful runs | Success rate | Reported average score | Interpretation |
|---|---:|---:|---:|---|
| Claude Sonnet 4.6 | 3/3 | 100% | 100 | Passed the documented three-run gate |
| MiniMax M2.7 | 2/3 | 66.7% | 88.3 | Did not meet the run-count / score gate |
| Gemini 3.1 Pro Preview | 0/3 | 0% | 33.3 overall | Report marks the path as infrastructure/test blocked; this is not evidence of poor coding ability |

<small>These are values transcribed from the upstream report, not independently reproduced in this repository. The sample is only three runs per model. The report is dated 2026-04-26, so it is a historical integration snapshot rather than a current provider leaderboard.</small>

### What the gauntlet does and does not show

It provides useful evidence about message delivery, relay, task references, duplicate suppression, transcript integrity, and integration reliability for one runtime path. It does **not** establish:

- that multi-agent coding beats a single agent;
- that code quality, task completion, or delivery speed improves;
- that total cost or human supervision decreases;
- that results generalize to Claude Code, Codex, Cursor, or other execution paths;
- that the tested provider/model versions represent current behavior.

A communication benchmark is not a software-engineering productivity benchmark.

## Roadmap and implementation caveats

The reviewed upstream roadmap lists major unfinished or in-progress areas such as always-on/cloud teams, account switching, long-task context management, a secure plugin system, and operation at 50–100+ agents. Treat these as upstream roadmap items, not verified shipped capabilities. Recheck the upstream repository before depending on any of them.

Before a production pilot, validate:

1. Crash/restart recovery and whether task/run state survives app restarts.
2. Worktree isolation, concurrent writes, merge conflicts, and cleanup.
3. Cancellation, retry, timeout, and orphaned-agent handling.
4. Hard budget enforcement across interactive and scheduled runs.
5. Credential boundaries and provider-specific data handling.
6. Dashboard/network exposure. The reviewed security notes warn that the standalone HTTP dashboard lacks built-in authentication and is intended for local/trusted networks; do not expose it publicly without an authenticated boundary.
7. Licensing. The reviewed repository declares AGPL-3.0. Review obligations before embedding or distributing modified/derived components.

The upstream local-first positioning does not mean providers receive no code or context: each connected runtime may send the prompts/files permitted by its own provider configuration.

## Recommendation

**Run a controlled pilot; do not make it the production control plane yet.**

Use it as an orchestration candidate for one isolated feature. Compare one agent against a small coordinated team using [the benchmark protocol](benchmark-protocol.md). Keep Engineering OS authoritative for tasks, dependencies, approvals, and evidence; keep the Hub authoritative for runtime sessions, provider routing, budgets, and execution attempts.

## Sources

- [Agent Teams AI repository](https://github.com/777genius/agent-teams-ai)
- [OpenCode Model Gauntlet results](https://github.com/777genius/agent-teams-ai/blob/main/docs/research/opencode-model-gauntlet-results.md)
- [Desktop comparison](https://github.com/777genius/agent-teams-ai/blob/main/docs/research/desktop-comparison-2026-11-06.md)
- [Agent protocols and routing research](https://github.com/777genius/agent-teams-ai/blob/main/docs/research/ai-agent-protocols-and-routing.md)
- [Security policy](https://github.com/777genius/agent-teams-ai/blob/main/.github/SECURITY.md)


## Hermes Agent assessment

Hermes is an agent runtime with built-in subagent delegation, independent child conversations and terminal sessions, configurable delegation routing, profiles, skills, memory, and optional Git worktree isolation. It can serve as an execution backend under the AI Coding Hub; it should not replace Engineering OS or Hub durable task, policy, and budget state.

### Documented capabilities

- Built-in `delegate_task` spawns child agents with isolated conversation context and terminal sessions; only final summaries return to the parent.
- `delegation.model` and `delegation.provider` can route a delegation batch to a worker model/provider. Default delegation does not expose a per-task model argument.
- Optional `advanced-delegation` plugin adds model-map and profile-route strategies.
- Optional `hermes-teammates` marketplace plugin adds named teammates with standing instructions, narrower toolsets, optional model routing, and a per-profile run ledger.
- Child worktree isolation is opt-in and scoped to Git/local-terminal operation. Unsupported backends can fall back to shared workspace behavior.
- Built-in children inherit parent enabled toolsets and provider credentials, with some tools blocked for leaf subagents. This is not equivalent to per-child least-privilege isolation.

### Integration caveats

1. Hub-owned task worktrees remain mandatory; do not rely solely on Hermes local child-worktree setting.
2. Keep delegation flat (`max_spawn_depth: 1`) for the first pilot. Nested orchestration increases cost and recovery complexity.
3. Use Teammates only when role-specific tool restrictions are needed; pin/review plugin and inherited MCP access.
4. Capture child routes, lifecycle events, worktree metadata, logs, and artifacts in Hub. Parent summaries alone are not verification evidence.
5. Keep secrets out of prompts/workspaces; use task-scoped credentials and enforce budgets/concurrency outside Hermes.
6. Keep messaging gateways and cron outside the first coding-runtime integration.
7. Hermes stock `/review` is full-privilege; use a Hub-controlled read-only reviewer or restricted Teammates role when read-only review is required.

### Official documentation

- [Hermes subagent delegation](https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation)
- [Hermes configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuration)
- [Hermes Git worktrees](https://hermes-agent.nousresearch.com/docs/user-guide/git-worktrees)
- [Delegation provider plugins](https://hermes-agent.nousresearch.com/docs/developer-guide/delegation-provider-plugin)
- [hermes-teammates marketplace plugin](https://hermes-agent.nousresearch.com/marketplace/hermes-teammates)

These are documented capabilities, not measured productivity or security results. Revalidate against pinned releases and plugins during benchmark and pilot phases.

Recommendation: run a controlled Hermes pilot as an optional runtime adapter. Keep Engineering OS authoritative for tasks, dependencies, approvals, and evidence; keep Hub authoritative for runtime sessions, provider routing, budgets, and execution attempts.
