# Subscription-first AI Native Engineering Operations Runbook

Status: implementation brief and operating policy. This document describes how an AI engineering agent should use operator-authorized subscription accounts within the existing AI Native platform. It is not evidence that provider accounts, quotas, adapters, or autonomous workers have been connected.

## 1. Purpose

The goal is to turn separately authenticated coding subscriptions into a reliable engineering capability without confusing plan tier, login state, model availability, usage allowance, concurrency, or permission to act.

The system should help an engineering agent:
- choose an eligible execution account and model for a task;
- select an appropriate autonomy level;
- preserve provider-native authentication and usage boundaries;
- coordinate builder, reviewer, and verifier roles;
- stop safely when evidence is missing or a usage limit is reached;
- produce reproducible task, test, review, and delivery evidence.

This is an operational layer over existing contracts. It must not create a second account inventory, quota ledger, model router, scheduler, task database, or approval system.

## 2. Existing architecture to reuse

| Concern | Canonical owner | Reuse |
|---|---|---|
| Provider account alias, auth and plan entitlement | P8 account entitlement | Existing account-entitlement snapshot schema and local-private inventory |
| Provider/model/tool capabilities | Runtime compatibility evidence and provider adapters | Exact CLI version, model alias, tools and permissions; documentation alone is not runtime proof |
| Current usage and pause/continue | P7 usage gate; provider-neutral Q5 gate where applicable | Fresh, run-scoped decisions; preserve provider-native usage windows |
| Capacity and concurrency | Phase 13 capacity | Minimum-of-caps policy and runtime canary evidence |
| Dispatch eligibility | P9 / canonical routing policy | Deterministic final gate; capacity does not itself authorize dispatch |
| Task lifecycle, ownership and approvals | Engineering OS | Existing task state machine and ownership leases |
| Sessions, workers, artifacts and durable orchestration | AI Coding Hub | Runtime-owned state; this repository only distributes contracts and templates |
| Agent roles, context and evaluation | Agent Intelligence | Reuse role profiles, context compiler and evaluation contracts |

The architecture and usage-gate foundations referenced here were merged: [AI Native control plane PR #156](https://github.com/Sohrabnazari/ai/pull/156), [provider-neutral usage gate PR #154](https://github.com/Sohrabnazari/ai/pull/154), [capacity integration PR #165](https://github.com/Sohrabnazari/ai/pull/165), and [design-first playbook PR #164](https://github.com/Sohrabnazari/ai/pull/164). Their merge does not imply that provider accounts, quotas, adapters, or workers have been connected; those still require fresh runtime evidence and the implementation gates below.

## 3. Account model: independent subscription slots

Treat each separately authenticated provider subscription as an independent account slot. The local operator inventory may contain opaque aliases such as claude-work-1, claude-work-2, or grok-work-1; these are examples only. The public repository must never contain real account identifiers, emails, credentials, cookies, session files, billing details, or live quota snapshots.

An account slot has separate evidence dimensions:

1. **Identity alias** — local opaque reference only.
2. **Authentication** — whether the provider-native CLI reports an authenticated session.
3. **Plan entitlement** — provider-reported or explicitly operator-attested tier, with source and timestamp.
4. **Model capability** — whether the exact model alias is available to that account and installed CLI version.
5. **Tool capability** — which tools, MCP servers, permissions and sandbox controls are supported.
6. **Usage state** — fresh provider-authoritative usage decision, retaining the provider's native window.
7. **Runtime capacity** — concurrency actually proven by tests and allowed by provider evidence and operator policy.

These dimensions are not interchangeable. A successful login does not prove a paid plan. A premium plan label does not prove a particular model, tool, remaining quota, context window, or parallel-session allowance. A model appearing in documentation does not prove it works in the installed runtime.

### Account isolation rules

- Keep subscriptions independently assigned. Do not add their quotas together or represent them as one larger allowance.
- Do not rotate identities automatically to evade a provider limit, cooldown, or usage policy.
- Do not transfer an in-progress task to another account silently. A change of account is a new, explicitly approved dispatch attempt with fresh entitlement and usage checks.
- Do not use API keys, API billing, third-party gateways, or another provider as a silent fallback for a subscription task.
- Do not infer allowance from token counts, estimated API cost, plan marketing, or historical usage.
- If a provider does not expose a documented authoritative usage source, mark usage unknown and require operator review or a policy-defined safe pause. Manual UI observations remain operator-attested, not authoritative.
- Store real inventory and evidence locally or in the Hub's protected secret/state stores. Commit only schemas, synthetic fixtures, policy and documentation.

## 4. Work classification and account selection

Before dispatch, classify the task by risk, complexity, uncertainty, required tools, repository scope, and expected verification.

| Work class | Typical examples | Preferred execution profile |
|---|---|---|
| Read-only discovery | Repository exploration, issue analysis, documentation research | Lowest-cost verified model with read-only permissions |
| Bounded implementation | One well-scoped ticket, isolated files, tests available | Verified worker model in a dedicated worktree |
| Complex design | Cross-module architecture, ambiguous requirements, security-sensitive changes | Strong reasoning/advisor capability; plan before implementation |
| Independent review | Diff review, threat analysis, test-gap review | Fresh context and preferably a different model/session from the builder |
| Verification | Run tests, inspect artifacts, validate acceptance criteria | Dedicated verifier role; do not let the builder self-certify |
| Release-sensitive action | Merge, publish, deploy, change production data | Human approval and separately authorized release workflow |

The router should select only among accounts that pass all mandatory gates. A candidate is eligible only if:
- the account is explicitly enabled for the task;
- authentication evidence is fresh;
- the plan and billing mode are known enough for the intended execution;
- the exact model and required tools are runtime-verified;
- usage is fresh and permits the attempt;
- capacity allows the requested concurrency;
- the task's autonomy and permission policy permit the requested actions.

If several accounts are eligible, use a deterministic policy: operator preference, task-role suitability, capability fit, usage freshness, then a stable tie-breaker. Do not use opaque round-robin rotation. Record why the selected candidate won and why alternatives were rejected, without logging sensitive account data.

If no candidate passes, do not dispatch. Return a structured blocked decision with missing evidence and the exact operator action needed.

## 5. Autonomy levels

Autonomy is a task-level permission contract, not a model property and not an entitlement granted by a premium subscription.

### Level 1 — supervised

- Agent may inspect, plan, propose edits and run explicitly allowed read-only checks.
- Ask before file modifications, package installation, network access, destructive commands, Git pushes, PR creation, or external side effects unless a task-specific policy already grants that action.
- Human reviews the plan and approves implementation scope.

Use for new repositories, unclear requirements, sensitive code, unfamiliar tools, or low-confidence provider evidence.

### Level 2 — bounded semi-autonomous

- Human approves the task plan, owned file list, acceptance criteria, permitted commands and worktree.
- Agent may implement within that scope, run allowed tests, fix its own findings and prepare a PR.
- Changes outside the declared ownership boundary, dependency upgrades, schema migrations, secrets access, production actions and policy changes require renewed approval.
- A separate reviewer and verifier must inspect the result.

This should be the default for ordinary engineering tickets once the repository and runtime have passed preflight.

### Level 3 — highly autonomous, still bounded

- Agent may decompose an approved initiative into dependency-aware tickets and execute non-overlapping tickets in isolated worktrees.
- It may schedule parallel work only when ownership/file boundaries do not conflict and the capacity gate allows it.
- It may run approved checks, collect evidence, open draft PRs and request review.
- It may not self-approve, merge, deploy, spend API budget, change account identity, raise concurrency, alter policy, or bypass failed checks.
- A human remains the release authority. Emergency stop, cancellation and revocation must be available.

High autonomy means fewer routine prompts inside a pre-approved boundary. It does not mean unrestricted shell access or unattended production authority.

## 6. End-to-end execution protocol

Every task follows this sequence:

1. **Intake** — normalize the request into outcome, constraints, acceptance criteria, risk, repository and requested autonomy.
2. **Context** — retrieve only relevant Global Brain, Project Brain, repository and task context. Record provenance and unresolved conflicts.
3. **Design** — identify domain language, assumptions, alternatives, interfaces, data ownership and failure modes. Ask the user only for decisions that materially block a safe plan.
4. **Task plan** — create or update the canonical Engineering OS task; declare dependencies, owner files, test impact and rollback approach.
5. **Preflight** — resolve the account alias locally; verify authentication, plan/billing mode, exact model/tool capability, usage gate, runtime version and capacity.
6. **Dispatch** — obtain a fresh P9 eligibility decision. Bind one account slot to one run attempt. Persist a redacted decision record.
7. **Implement** — use a dedicated worktree and least-privilege permissions. Keep changes inside the declared ownership boundary.
8. **Review** — run a fresh read-only review. Fix findings above the configured confidence threshold; do not allow the builder to suppress review findings.
9. **Verify** — run repository-defined lint, type-check, tests, build, security and acceptance checks. Record exact commands, versions, exit codes and artifact references.
10. **Deliver** — summarize changed files, behavior, risks, test evidence, known gaps and rollback. Open a draft PR when authorized.
11. **Close or recover** — update canonical task state. On limit, timeout, cancellation or worker loss, checkpoint safely and pause. Resume only with fresh preflight and explicit approval under the recovery policy.

A run must not claim success merely because the model returned a completion message. Completion requires task acceptance and evidence.

## 7. Usage, capacity and scale-up

Keep usage and capacity provider-native. A five-hour window, weekly allowance, feature-specific limit and unknown allowance are not directly comparable and must not be normalized into a fake common quota.

Use the existing minimum-of-caps principle:

**effective_cap = min(provider_cap, runtime_tested_cap, operator_cap, policy_cap, usage_cap)**

Include account-state/freshness restrictions where the existing evaluator defines them. A capacity decision is not dispatch authorization; the final dispatch gate remains P9.

Conservative operating rules:
- Start at one active session unless a reviewed policy and runtime evidence permit more.
- Unknown, stale, future-dated, non-authoritative or missing usage evidence blocks automated scale-up.
- Near-limit usage reduces activity according to the existing gate; a reached limit pauses the affected account.
- Increase concurrency only after exact-model runtime probes, authoritative provider evidence where available, repeated observations, successful canaries and explicit operator approval.
- Never infer parallel sessions from a plan name or a marketing multiplier.
- Do not pool account capacity. Capacity is evaluated per account slot and per run.

The numerical limits and canary requirements must come from the canonical Phase 13 policy/evaluator, not be copied into a second configuration here.

## 8. Observability and privacy

For each dispatch attempt, record a redacted event with:
- task/run/attempt reference;
- opaque account alias and provider product;
- model alias and CLI/runtime version;
- plan evidence source and freshness classification;
- usage-gate decision ID, source class, native window and freshness;
- capability and capacity decision references;
- autonomy level, approved permission set and selected worktree;
- start/end time, status, cancellation/exit reason;
- test/review evidence references and artifact hashes.

Never log or commit:
- passwords, OAuth tokens, API keys, cookies, browser storage or session files;
- provider account IDs, personal emails or payment details;
- raw account pages, raw usage exports or environment dumps;
- private source code or Brain content outside its owning project/runtime.

Telemetry must distinguish measured provider usage from estimates and local engineering metrics. Do not label API-equivalent token cost as subscription spend or allowance.

## 9. Failure and recovery behavior

| Condition | Required behavior |
|---|---|
| Authentication missing/expired | Block dispatch; ask operator to authenticate locally |
| Plan unknown or stale | Block plan-dependent routing; request a fresh attestation |
| Exact model/tool unavailable | Reject candidate; do not silently downgrade |
| Usage unknown/stale/at limit | Pause the account; do not rotate to evade the limit |
| Capacity evidence missing | Keep the conservative cap; no automatic scale-up |
| Provider CLI crashes or emits malformed output | Mark attempt failed/unknown; preserve logs after redaction; do not mark task complete |
| Worker lost or task cancelled | Persist checkpoint and event; require recovery preflight |
| Review or required check fails | Keep task incomplete; fix or request human decision |
| Account selection changes | Create a new attempt and re-run all gates |
| Approval revoked | Stop new actions, cancel active work where safely possible, and record the revocation |

## 10. Implementation plan for an AI coding agent

The agent implementing this runbook must first inspect the current main branch and open PR stack, then produce a no-write implementation plan. It must reuse the canonical schemas and owners listed in Section 2.

| Work package | Deliverable | Exit criteria |
|---|---|---|
| W0 — reconcile | Map existing schemas, evaluators, adapters, PR dependencies and ownership | No duplicate source of truth; unresolved conflicts listed |
| W1 — local account preflight | Safe local report of opaque aliases, authentication and entitlement evidence | No secret reads or private identifiers in output |
| W2 — deterministic candidate evaluation | Explainable eligibility decision using P8/P7-or-Q5/P13/P9 | Unknown/stale evidence fails closed; provider-native windows preserved |
| W3 — autonomy policy | Task-level supervised, bounded and highly autonomous permission profiles | Permission tests prove each boundary; no model can grant itself authority |
| W4 — run binding and events | Bind one account to one run attempt; redacted audit events | Account changes create new attempts; no automatic rotation |
| W5 — Hub integration | Consume the existing task, approval, usage, capacity and worker contracts | No duplicate scheduler/task store; cancellation and recovery tested |
| W6 — evaluation and rollout | Synthetic tests, disposable-repo canaries, shadow mode and staged rollout | Measured evidence, operator sign-off and rollback plan |

Do not start W5 until W0 identifies the actual Hub repository/API and the canonical contracts have been reconciled. Do not claim a provider adapter is live until a real operator-authorized smoke test has been run and its evidence recorded.

### Required implementation tests

- Separate accounts remain isolated; no quota arithmetic across accounts.
- Plan attestation, authentication, model capability and usage are independent gates.
- Missing, stale, future-dated and contradictory evidence fails closed.
- Manual observations cannot be promoted to authoritative usage.
- Provider-native usage windows are preserved without cross-provider comparison.
- Model/tool mismatch and silent downgrade are rejected.
- Account identity cannot change within an attempt.
- No automatic API fallback, account rotation, quota pooling or plan upgrade.
- Autonomy levels enforce their permission boundaries.
- Parallel dispatch requires non-overlapping ownership and a passing capacity decision.
- Cancellation, timeout, malformed output, worker loss and recovery preserve task state.
- Logs and artifacts contain no credentials or personal account identifiers.

## 11. Progress reporting standard

Report three different measures; never combine them into one misleading percentage:

1. **Contract coverage** — schemas, policies, docs and offline evaluators present.
2. **Implementation coverage** — adapters, Hub integration and executable workflows implemented.
3. **Operational evidence** — provider login, exact model/tool probes, usage source, concurrency canaries and successful end-to-end tasks verified on an authorized machine.

A document or synthetic fixture can improve contract coverage only. It cannot count as a live account, provider adapter, runtime, or production capability.

Every implementation PR should state:
- total phases/work packages and current phase;
- artifact progress and accepted completion separately;
- files changed and existing contracts reused;
- tests run with exact commands and results;
- CI state (including startup failures or missing runs);
- live provider evidence explicitly marked verified or not verified;
- limitations, operator actions and rollback plan.

## 12. Agent instruction

When asked to implement this design, begin with repository/PR audit and a written plan. Read the relevant README and architecture documents before editing. Select one non-duplicate work package, create a dedicated branch, lock file ownership, add tests before implementation where practical, and submit a reviewable PR. Do not merge, deploy, enable paid API use, inspect credentials, change subscriptions, or raise concurrency without explicit operator authorization.

The objective is dependable AI-native engineering throughput—not maximizing simultaneous sessions. Prefer the smallest verified execution capacity that delivers correct, reviewable, recoverable work.
