# Hermes Agent runtime integration

**Status:** Phase 2 runtime integration contract. This is a reusable integration specification, not a claim that a production Hermes adapter or AI Coding Hub runtime has been implemented.

## Decision

Treat [Hermes Agent](https://github.com/NousResearch/hermes-agent) as an optional, provider-capable agent runtime behind the AI Coding Hub runtime-adapter boundary. Do not make Hermes the Engineering OS, canonical task database, provider gateway, or workspace manager.

Hermes is useful where its native capabilities reduce implementation effort: built-in child delegation, independent child contexts and terminals, configurable worker routing, optional per-task routing plugins, named specialist profiles, local Git worktree isolation, persistent sessions/skills, and optional messaging/scheduled execution.

Engineering OS and the Hub retain authoritative task graph, budgets, run records, policy decisions, approvals, and evidence.

## Ownership and integration boundary

| Concern | Authoritative owner | Hermes responsibility |
|---|---|---|
| Project, initiative, task, acceptance criteria | Engineering OS | Receives a bounded task brief |
| Dependencies, write ownership, concurrency admission | Engineering OS / Hub scheduler | Executes only admitted child tasks |
| Provider/model policy and budget | AI Coding Hub gateway | Uses the route supplied by the adapter |
| Parent/child execution | AI Coding Hub run coordinator | Runs parent session and delegated children |
| Persistent project workspace and task worktree | Hub workspace manager | Uses assigned checkout; may add local child worktrees |
| Skills and reusable knowledge | Global Brain / Project Brain | Consumes versioned, scoped projections |
| Verification evidence and completion state | Engineering OS | Returns artifacts/events for normalization |
| Push, PR, merge, release, deployment | Approval policy / human operator | Must not perform without approved action |

Hermes' own Kanban board, profile ledger, memory, and session store are runtime-local conveniences. They must not become a second source of truth for Engineering OS tasks or Project Brain knowledge. The Hub stores stable IDs and references to Hermes sessions/children rather than copying Hermes state into the OS.

## Execution topology

~~~mermaid
flowchart TD
  OS[Engineering OS task and dependency graph] --> HUB[AI Coding Hub scheduler and policy]
  HUB --> ADAPTER[Hermes runtime adapter]
  ADAPTER --> PARENT[Hermes parent / coordinator session]
  PARENT --> A[Explorer child]
  PARENT --> B[Implementer child]
  PARENT --> C[Test or review child]
  A --> ART[Normalized events and artifacts]
  B --> ART
  C --> ART
  ART --> HUB
  HUB --> VERIFY[Independent Hub verifier and reviewer]
  VERIFY --> OS
  OS --> APPROVAL[Human approval for publication]
~~~

The diagram is logical. The Hub owns scheduling and durable state; Hermes executes the parent session and delegated children.

## Role mapping

| Platform role | Hermes mapping | Rule |
|---|---|---|
| Coordinator | Parent Hermes session | Decomposes only within approved scope |
| Advisor | Separate read-only session or Hub-selected reviewer | Parent cannot independently approve its own plan |
| Explorer | Read-only child / named teammate | No write permissions |
| Implementer | Child or named teammate with scoped write access | One OS task owner and disjoint write scope |
| Reviewer | Hub-selected read-only reviewer or a named Teammates reviewer with restricted tools | Inspect final diff in a fresh context; stock /review is full-privilege and must not be assumed read-only |
| Verifier | Hub verifier or constrained teammate | Hub captures command, exit code, duration, artifacts |
| Integrator | Hub-owned integration run or designated parent | Reconcile branches; do not merge unreviewed work |

## Adapter contract

The Hub adapter translates its runtime-neutral contract into the supported Hermes execution surface. This is a Hub contract proposal, not a claim about Hermes native SDK method names.

~~~ts
type RuntimeTask = {
  taskId: string;
  runId: string;
  projectId: string;
  baseRevision: string;
  goal: string;
  acceptanceCriteria: string[];
  ownerFiles: string[];
  allowedTools: string[];
  providerRoute: { provider: string; model: string };
  childPolicy: {
    maxChildren: number;
    maxDepth: 1 | 2;
    worktreeIsolation: "hub" | "hermes-local" | "none";
  };
  budget: { maxCostUsd?: number; maxTokens?: number };
  timeoutSeconds: number;
};

interface AgentRuntime {
  start(task: RuntimeTask): Promise<{ executionId: string }>;
  getStatus(executionId: string): Promise<RuntimeStatus>;
  getEvents(executionId: string, cursor?: string): AsyncIterable<RuntimeEvent>;
  cancel(executionId: string): Promise<void>;
  collectArtifacts(executionId: string): Promise<RuntimeArtifact[]>;
}
~~~

Normalize at least: parent and child execution IDs; task/run IDs and immutable base revision; provider, exact model, runtime and plugin versions; resolved child routes; child goal/status/timestamps/cancellation reason; worktree path/branch/base SHA/changed paths; tool/process events, exit codes, usage and artifact references; explicit capability gaps.

A Hermes summary is not sufficient evidence by itself. Preserve raw logs/artifacts and independently inspect the final Git diff and verification outputs.

## Hermes capability mapping and constraints

| Capability | Hermes behavior | Hub integration rule |
|---|---|---|
| Built-in delegation | delegate_task creates child agents with fresh context and terminal sessions; parent receives final summaries | Track children as execution records under one Hub task/run |
| Default child model | delegation.model/provider apply to the delegation batch; otherwise children inherit parent route | Record resolved route; do not assume per-child routing |
| Per-task route selection | Optional advanced-delegation plugin supports model maps and profile routes | Optional dependency; allowlist and pin version |
| Named specialist roles | Optional hermes-teammates marketplace plugin defines standing instructions, toolsets, optional model routes and run ledger | Use only when role-level least privilege is needed; pin/review plugin |
| Tool access | Built-in children inherit parent's enabled toolsets; some tools are blocked for leaf children | Start parent with minimum toolsets; do not rely on prompts to reduce permissions |
| Nested delegation | max_spawn_depth defaults to 1; higher depth permits nested orchestrators | Keep depth 1 initially; depth 2 needs policy and budget tests |
| Worktree isolation | Opt-in and Git/local-terminal scoped; unsupported backends can fall back to shared workspace | Hub task worktrees remain mandatory; validate returned child worktree metadata |
| Credentials | Built-in children inherit parent provider configuration and credentials; profile routing may select another profile's credentials | Use task-scoped credentials; never expose secrets in prompts/workspaces |
| Memory | Child memory writes are blocked by default; parent/profile memory is runtime state | Brain remains canonical; promotion requires reviewed artifact |
| Cancellation | Parent stop/close propagates to owned background children | Hub cancellation must stop parent and reconcile all children |
| Messaging and cron | Optional gateway and scheduling features | Exclude from initial coding adapter; separate identity/approval review |

### Important implementation caveats

1. **Worktree fallback:** Hermes child worktree isolation is local-terminal and Git-only. It can degrade to shared workspace behavior on Docker, SSH, Modal, or unsupported environments. The Hub must create and enforce its own task worktree before starting Hermes. Never infer isolation from configuration alone.
2. **Inherited tools:** Built-in children inherit parent toolsets. delegate_task does not accept a per-child toolset parameter. Start the parent with minimum necessary tools. Teammates can narrow named teammate toolsets, but inherited MCP access must also be reviewed. Hermes' stock /review launches a full-privilege reviewer; use a Hub-controlled read-only reviewer or a restricted Teammates role when independent read-only review is required.
3. **Global default route:** Default delegation model/provider is global to the delegation batch, not a per-task model parameter. Per-task selection requires a supported routing plugin or separate parent/profile execution.
4. **No autonomous scope expansion:** Hermes children cannot ask the user for clarification. Missing requirements return to Hub/operator as a blocked task.
5. **No publication authority:** Push, PR publication, merge, release, deployment, secret access, and budget/scope expansion remain Hub approval-gated.

## Initial deployment profile

Start with one Hermes parent and two or three children maximum; one worker route; flat delegation (max_spawn_depth 1); Hub-owned task worktree; no public messaging gateway, cron, or external side effects; independent Hub verification and read-only review; human approval before publication.

Do not copy literal model IDs from examples. Resolve parent and worker models through Hub provider policy and record actual IDs.

Illustrative local-terminal profile (render values from Hub policy; do not commit credentials):

~~~yaml
delegation:
  max_concurrent_children: 3
  max_spawn_depth: 1
  worktree_isolation: true
  # Set only after the Hub resolves and approves a child route:
  # model: "<resolved-provider>/<resolved-worker-model>"
  # provider: "<resolved-provider>"
~~~

This is not a universal configuration for remote worker backends. Disable/avoid Hermes-local worktree isolation when the backend cannot guarantee it, while retaining Hub worktree isolation.

## Failure and recovery contract

- Parent start failure: fail the Hub run with provider/runtime classification; do not create child tasks.
- Child start failure: record the child as failed; parent may continue only if OS dependencies permit.
- Child timeout/cancellation: capture partial artifacts, stop descendants, retain worktree for inspection.
- Parent cancellation: request Hermes cancellation, wait for child terminal states, reconcile surviving processes/worktrees before releasing Hub lease.
- Lost event stream: reconnect from cursor if supported; otherwise mark event coverage incomplete and reconcile from status plus Git/artifacts.
- Provider/runtime restart: create a new immutable Hub run attempt; never silently reuse partial child output as a successful retry.
- Worktree inspection failure: preserve workspace and flag operator cleanup; do not prune based on missing metadata.
- Unsupported capability: fail closed or route elsewhere only through explicit Hub policy.

## Security and policy checklist

- [ ] Hub creates a per-task worktree from recorded base revision.
- [ ] Worker is non-root with bounded filesystem, process, CPU, memory, disk, time, and network access.
- [ ] No host Docker socket, control-plane database credentials, or unrestricted home mounts.
- [ ] Parent and children receive task-scoped credentials and minimum enabled toolsets.
- [ ] MCP tools are allowlisted per project and inherited child access is reviewed.
- [ ] Concurrency, nesting depth, timeout, and spend are enforced by Hub as well as configured in Hermes.
- [ ] Child outputs remain untrusted until diff review and verification.
- [ ] Logs do not capture secrets/source contents unless retention policy allows it.
- [ ] Push, PR, merge, release, deploy, destructive actions, and scope/budget expansion require exact-payload approval.
- [ ] Hermes, plugins, providers, and worker image versions are pinned and recorded.

## Official Hermes references

- [Subagent delegation](https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation)
- [Configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuration)
- [Git worktrees](https://hermes-agent.nousresearch.com/docs/user-guide/git-worktrees)
- [Delegation provider plugins](https://hermes-agent.nousresearch.com/docs/developer-guide/delegation-provider-plugin)
- [hermes-teammates marketplace plugin](https://hermes-agent.nousresearch.com/marketplace/hermes-teammates)

Revalidate behavior against pinned Hermes and plugin versions during benchmark/pilot phases. Documentation is not execution evidence.
