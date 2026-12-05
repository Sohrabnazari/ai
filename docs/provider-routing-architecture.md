# Phase 11 — Adaptive Provider Routing & Cross-Provider Handoff

Status: contract foundation in progress. This is a provider-neutral contract for the reusable distribution repository and the separate AI Coding Hub runtime. It does not implement a live gateway, provider process runner, credential vault, worker manager, or dashboard.

## Goal

Select the best eligible provider/model for each engineering task based on required capabilities, risk, quality, latency, health, and available subscription/API budget. Start with one Claude Code native-subscription connection while allowing providers to be registered later without rewriting the orchestrator.

Provider/model selection must never change the approved task scope, agent role, acceptance criteria, canonical context, or evidence requirements.

## Ownership boundary

- This repository owns schemas, provider-neutral contracts, routing policy examples, fixtures, and validators.
- Agent Intelligence owns agent profiles, provider capability evidence, and evaluation definitions.
- Engineering OS remains authoritative for task state, approvals, dependencies, and path ownership.
- The separate AI Coding Hub owns runtime adapters, scheduling, credentials, usage ingestion, checkpoints, provider switching, and operator controls.
- Project repositories own source code and project-specific context.

Do not add credentials, private Brain exports, project source code, database migrations, live server code, or worker images here.

## Logical architecture

~~~mermaid
flowchart TD
  T[Engineering OS task + approved scope] --> C[Task classifier]
  K[Global / Project Brain] --> X[Context and skill compiler]
  T --> X
  A[Agent profile + workflow] --> R[Provider/model router]
  C --> R
  X --> P[Versioned task context package]
  P --> R
  PC[Compatibility registry] --> R
  U[Usage, budget and provider health] --> R
  R --> AD[Provider adapter registry]
  AD --> W[Single-writer worker]
  W --> V[Review, verification and evidence]
  W --> H[Checkpoint / handoff]
  H --> R
  V --> O[Approval-gated result]
  R --> M[Run telemetry and evaluation]
~~~

This is a logical flow, not a deployed topology. The router selects; adapters execute; Engineering OS owns task state; workers enforce filesystem and command boundaries.

## Adapter contract

Each adapter implements a normalized lifecycle while preserving provider-specific behavior:

~~~ts
interface AIProviderAdapter {
  readonly id: string;
  discoverModels(): Promise<ModelCapability[]>;
  authenticate(): Promise<AuthStatus>;
  execute(request: AgentRequest): Promise<AgentResult>;
  getUsage(sessionId: string): Promise<UsageMetrics | null>;
  healthCheck(): Promise<ProviderHealth>;
  cancel(sessionId: string): Promise<void>;
}
~~~

The contract also records adapter and CLI/SDK versions, auth mode, structured lifecycle events, session identifiers, cancellation, permission controls, supported output formats, usage provenance, and capability gaps. A provider is not eligible merely because its CLI starts.

Use native provider execution paths where subscription entitlements are involved. Do not silently replace Claude Code native subscription authentication with an Anthropic API key, third-party gateway, or another billing route. Subscription allowance and API billing are separate budget sources.

## Initial provider policy

| Provider | Initial state | Authentication / billing |
|---|---|---|
| Claude Code | Enabled | Native Claude Code subscription; discover available models at runtime |
| OpenAI Codex CLI | Disabled | Own CLI authentication and separate usage/budget accounting |
| Google Gemini CLI | Disabled | Own CLI authentication and separate usage/budget accounting |
| xAI Grok Build | Disabled | Own CLI authentication and separate usage/budget accounting |
| Cursor Agent | Disabled | Own CLI authentication and separate usage/budget accounting |

Claude is the only enabled provider initially. The router may select only models exposed by the authenticated runtime and supported by the task. A subscription tier is not a model ID; do not infer availability from a static model name.

Optional providers remain disabled until authentication, pinned CLI versions, compatibility tests, an explicit budget, and user approval exist. The default external API spend ceiling is USD 0. Provider switching must never silently create a paid API charge.

## Routing decision

### Hard eligibility gates

Reject a candidate before scoring if it is disabled, unhealthy, unauthenticated, incompatible, lacks required capabilities, cannot honor the task security/scope/worker policy, lacks the required model or context capacity, exceeds a budget, or requires unapproved billing or permissions.

Fallback must not bypass security, authorization, budget, or approval gates.

### Candidate ranking

After hard gates, rank eligible candidates using measured task-specific signals:

- capability match and compatibility evidence;
- success rate on comparable task classes;
- independently evaluated quality and regression rate;
- expected token/context consumption and budget headroom;
- latency and provider health;
- task risk, uncertainty, complexity, and reasoning requirements;
- user preference and provider-specific feature needs.

Weights are configurable, not hard-coded truth. Persist the selected and rejected candidates with reasons, policy version, model/CLI versions, and outcome. Do not optimize only for cost or speed.

Initial task classes: discovery, research, planning, architecture, routine/complex implementation, review, testing/verification, documentation, performance, security-sensitive changes, and operations.

### Retry and escalation

- Retry transient process/network failures only within a bounded policy.
- Do not switch models to compensate for missing repository information, unavailable dependencies, invalid credentials, or denied permissions.
- Escalate reasoning/quality failures only after recording the failed attempt and evidence.
- Preserve acceptance criteria and approved write scope across attempts.
- Stop for human review on security regressions, data-scope violations, conflicting edits, budget exhaustion, or unverified high-risk changes.

## Subscription, API budget, and usage accounting

Track usage by provider, model, adapter/CLI version, authentication mode, task, run attempt, and billing mode. Keep subscription usage, API-metered tokens/cost, estimates, and unavailable usage distinct.

Never invent dollar costs for a subscription. If exact subscription usage is unavailable, report unknown rather than zero and rely on provider-native account controls. Default policy: Claude native subscription only, USD 0 external API spend, paid fallback disabled without approval, and per-task attempt/time/usage ceilings. Usage records are append-only and linked to immutable run attempts.

## Subscription-limit handoff policy

A source subscription limit is a **run pause trigger**, not permission to rotate accounts or silently dispatch another provider. Reuse the Phase 12 P7 usage gate and recovery journal:

1. Pause the source run when an authoritative provider signal reports the limit reached. If usage is unknown, stale, estimated, or only operator-observed, keep the run in human review; never infer remaining quota from token counts or plan tier.
2. Preserve the task's canonical Engineering OS state and checkpoint the worker workspace, including tracked and untracked changes, immutable Git references, patch digest, changed-file manifest, validation evidence, and exclusive ownership/fencing metadata.
3. Prepare a handoff package from the existing provider-handoff contract. Transfer approved task requirements, acceptance criteria, decisions, blockers, relevant context/source references, and unfinished work—not private reasoning, raw transcripts, credentials, or raw session IDs.
4. Require an explicit operator decision to use the destination provider. The destination must independently pass its native authentication, subscription-billing, model/capability, compatibility, workspace, and policy checks. A provider CLI being installed or authenticated does not prove subscription billing or available quota.
5. Release the source write lease before granting the destination lease. The receiving worker verifies the checkpoint and existing diff before continuing. Only one provider may write to a task worktree at a time.
6. Re-run the remaining acceptance checks and independent review. The receiving worker cannot mark the Engineering OS task complete or publish/merge/deploy it.

For the first vertical slice, support **operator-approved, one-task handoff** only. Do not enable automatic provider switching, account rotation, quota pooling, API-key fallback, or dynamic provider scoring. Codex remains disabled in the initial registry until its native subscription path, capabilities, compatibility, and budget policy are independently verified and explicitly enabled. This preserves the Phase 12 P7 fail-closed rule while allowing a separately authorized provider handoff as a distinct run—not an automatic resume of the exhausted subscription.

## Cross-provider handoff

Conversation history and private reasoning are not portable execution state. Transfer an explicit task checkpoint, not a transcript.

Required package:
- task ID, approved requirements, acceptance criteria, and current state;
- base/current commit, worktree identity, changed files, patch hash/reference;
- plan, implementation summary, decisions, unresolved questions, and blockers;
- context manifest and source references with scope/trust metadata;
- validation commands, exit codes, logs/artifacts, and known failures;
- previous provider/model/adapter versions and handoff reason;
- write-ownership lease/fencing token and checkpoint timestamp.

Protocol:
1. Pause the worker and stop accepting new writes.
2. Wait for or cancel in-flight operations; record the terminal result.
3. Create a Git checkpoint and immutable patch/artifact references.
4. Release or transfer the write lease using Engineering OS ownership rules.
5. Validate the package and destination capability requirements.
6. Start the new provider in the isolated worktree only after exclusive ownership is granted.
7. Require acknowledgement of task, scope, checkpoint, and remaining criteria.
8. Re-run relevant verification and preserve both attempts and evidence.

Only one provider may write to a worktree at a time. Reviewers may be read-only. Handoff does not authorize push, PR, merge, deployment, secrets access, or scope expansion.

## Dynamic provider onboarding

1. Install/locate the supported CLI or SDK in the worker image.
2. Register an adapter manifest with execution/auth modes and capabilities.
3. Authenticate through the provider's secure flow; store credentials in the runtime secret store.
4. Discover models and pin adapter/CLI versions.
5. Run compatibility tests: read-only, bounded write, denied action, structured output, resume, cancellation, timeout, usage capture, credential isolation, and worker recovery.
6. Store evidence and capability gaps.
7. Enable only after explicit approval and budget configuration.
8. Hot-reload for new tasks; existing runs retain pinned versions.

Never hot-swap an uncheckpointed execution.

## Observability and evaluation

Record task class/risk, selected/rejected candidates, provider/model/CLI versions, auth/billing modes, routing reason, usage, latency, retries, handoffs, verification, and outcome. Evaluate first-pass success, verified acceptance, regressions, handoff/recovery success, latency, subscription consumption, API spend, and human intervention using repeatable golden tasks. Show sample size and task mix; do not claim improvement from anecdotes.

## Related contracts

- [Agent Intelligence architecture](agent-intelligence-architecture.md)
- [Agent Intelligence implementation plan](agent-intelligence-implementation-plan.md)
- [Provider execution-mode matrix](provider-execution-matrix.md)
- [Remote AI Hub architecture](remote-ai-hub-architecture.md)
- [Remote AI Hub implementation plan](remote-ai-hub-implementation-plan.md)
- [Engineering ownership contract](engineering-ownership-contract.md)

## Non-goals

This contract slice does not execute providers, authenticate users, measure live subscription usage, implement model scoring, or transfer running processes. Those are runtime deliverables for the separate AI Coding Hub and require H0/H3/H4 evidence.
