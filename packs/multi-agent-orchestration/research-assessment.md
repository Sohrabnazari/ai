# Agent Teams AI and Hermes Agent — research assessment

**Assessment snapshot:** 2026-11-29  
**Candidates:** [777genius/agent-teams-ai](https://github.com/777genius/agent-teams-ai) and [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)

## Candidate A: Agent Teams AI

Agent Teams AI is an Electron desktop orchestration application for organizing multiple coding agents into teams. It coordinates existing coding runtimes rather than replacing their underlying model/code-generation engines. Reviewed documentation describes integrations for Claude Code, Codex, OpenCode, Cursor, and other runtimes.

Its concepts include team/role organization, task assignment and dependencies, agent messaging, cross-team coordination, Kanban task tracking, peer review and diff approval, optional Git worktree isolation, scheduled agents, and token/cost visibility.

**Architectural fit:** a candidate orchestration/control interface above coding runtimes. Reusable role contracts and benchmark procedures belong in this capability pack. Runtime sessions, durable orchestration state, secrets, and worker services remain in the separate AI Coding Hub / Engineering OS architecture.

### Evidence and limitations

The upstream desktop comparison is qualitative, documentation-based research, not a controlled coding benchmark. The [OpenCode Model Gauntlet report](https://github.com/777genius/agent-teams-ai/blob/main/docs/research/opencode-model-gauntlet-results.md) tests communication and orchestration through one OpenCode path: bootstrap, messages, relay, concurrency, task references, transcript integrity, duplicate suppression, and latency.

| Model in report | Successful runs | Success rate | Reported average score | Interpretation |
|---|---:|---:|---:|---|
| Claude Sonnet 4.6 | 3/3 | 100% | 100 | Passed the documented three-run gate |
| MiniMax M2.7 | 2/3 | 66.7% | 88.3 | Did not meet run-count / score gate |
| Gemini 3.1 Pro Preview | 0/3 | 0% | 33.3 overall | Report marks path infrastructure/test blocked; not evidence of poor coding ability |

These values are transcribed from the upstream report, not independently reproduced here. Three runs per model are insufficient to establish coding productivity. The report is dated 2026-04-26 and is a historical integration snapshot.

The gauntlet does **not** establish that multi-agent coding beats a single agent, improves code quality, reduces cost/human supervision, or generalizes to other runtimes.

Before a production pilot, validate crash/restart recovery, worktree isolation, cancellation, retries, budget enforcement, credential boundaries, dashboard exposure, and licensing. The reviewed repository declares AGPL-3.0; review obligations before embedding or distributing modified/derived components.

## Candidate B: Hermes Agent

Hermes is an agent runtime with built-in subagent delegation, independent child conversations and terminal sessions, configurable delegation routing, profiles, skills, memory, and optional Git worktree isolation. It can serve as an execution backend under the AI Coding Hub; it should not replace Engineering OS or Hub durable task, policy, and budget state.

### Documented capabilities

- Built-in delegate_task spawns child agents with isolated conversation context and terminal sessions; only final summaries return to the parent.
- delegation.model/provider can route a delegation batch to a worker model/provider. Default delegation does not expose a per-task model argument.
- Optional advanced-delegation plugin adds model-map and profile-route strategies.
- Optional hermes-teammates marketplace plugin adds named teammates with standing instructions, narrower toolsets, optional model routing, and a per-profile run ledger.
- Child worktree isolation is opt-in and scoped to Git/local-terminal operation. Unsupported backends can fall back to shared workspace behavior.
- Built-in children inherit parent enabled toolsets and provider credentials, with some tools blocked for leaf subagents. This is not equivalent to per-child least-privilege isolation.

### Integration caveats

1. Hub-owned task worktrees remain mandatory; do not rely solely on Hermes local child-worktree setting.
2. Keep delegation flat (max_spawn_depth 1) for the first pilot. Nested orchestration increases cost and recovery complexity.
3. Use Teammates only when role-specific tool restrictions are needed; pin/review plugin and inherited MCP access.
4. Capture child routes, lifecycle events, worktree metadata, logs, and artifacts in Hub. Parent summaries alone are not verification evidence.
5. Keep secrets out of prompts/workspaces; use task-scoped credentials and enforce budgets/concurrency outside Hermes.
6. Keep messaging gateways and cron outside the first coding-runtime integration.

### Official documentation

- [Hermes subagent delegation](https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation)
- [Hermes configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuration)
- [Hermes Git worktrees](https://hermes-agent.nousresearch.com/docs/user-guide/git-worktrees)
- [Delegation provider plugins](https://hermes-agent.nousresearch.com/docs/developer-guide/delegation-provider-plugin)
- [hermes-teammates marketplace plugin](https://hermes-agent.nousresearch.com/marketplace/hermes-teammates)

These are documented capabilities, not measured productivity or security results. Revalidate against pinned releases and plugins during benchmark and pilot phases.

## Recommendation

Run a controlled pilot; do not make either candidate the production control plane yet. Use Hermes as an optional runtime adapter candidate and compare it against the current single-agent workflow using [the benchmark protocol](benchmark-protocol.md).

Keep Engineering OS authoritative for tasks, dependencies, approvals, and evidence; keep Hub authoritative for runtime sessions, provider routing, budgets, and execution attempts.

## Sources

- [Agent Teams AI repository](https://github.com/777genius/agent-teams-ai)
- [OpenCode Model Gauntlet results](https://github.com/777genius/agent-teams-ai/blob/main/docs/research/opencode-model-gauntlet-results.md)
- [Hermes Agent repository](https://github.com/NousResearch/hermes-agent)
- [Hermes delegation docs](https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation)
