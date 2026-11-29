# Phase 11 — Implementation plan

## Milestones

| ID | Milestone | Deliverable | Exit gate |
|---|---|---|---|
| C1 | Subscription-only execution boundary | Auth/billing contract and no-API fallback | Runtime rejects API-key and non-Claude execution |
| C2 | Runtime capability discovery | Versioned Claude Code capability snapshot | Every enabled alias is verified in the installed runtime |
| C3 | Task intelligence and skill matching | Task classification, complexity/risk scoring, skill retrieval | Golden classification fixtures pass; unknown/high-risk tasks fail safe |
| C4 | Capability routing and escalation | Versioned policy, least-capable-tier selection, failure taxonomy | Deterministic tests prove risk floors and evidence-based escalation |
| C5 | Bounded orchestration | DAG, ownership leases, worktrees, concurrency, retry and approval contracts | No overlapping writers; critical actions remain approval-gated |
| C6 | Usage intelligence | Append-only usage events, metric and dashboard contract | Token telemetry cannot be reported as actual subscription quota |
| C7 | Evaluation and policy governance | Golden tasks, baseline, policy versioning and change proposals | Repeatable benchmark validates quality and efficiency before rollout |

## Delivery sequence

1. **Contracts (this PR):** routing policy, capability example, usage schema, architecture, roadmap, and validators.
2. **Runtime discovery:** implement a Claude Code adapter in the runtime owner; capture CLI version and verified model capabilities without exposing credentials.
3. **Task intelligence:** classify tasks, retrieve existing skills, calculate complexity/risk, and emit an auditable routing decision.
4. **Execution:** dispatch bounded workers with DAG dependencies, isolated worktrees, path ownership, cancellation, and retry limits.
5. **Verification and escalation:** run required checks, classify failures, escalate only on capability failures, and stop on critical regressions.
6. **Usage reporting:** aggregate per-attempt telemetry; connect actual subscription usage only through an authoritative supported account source.
7. **Evaluation and rollout:** benchmark golden tasks, compare quality/latency/token efficiency, review policy changes, and enable routing gradually.

## Phase 11 progress

| Dimension | Evidence | Status |
|---|---|---|
| Contract areas | 7/7 represented by policy, schemas, examples, docs, and validation | Present on this branch; CI/review pending |
| Runtime behavior | 0/7 runtime milestones verified | Not implemented in this template repository |
| Model availability and account auth | No account-specific runtime snapshot | Not run |
| Subscription allowance integration | No authoritative source connected | Not run |
| Golden-task benchmark | No baseline executed | Not run |

A schema or policy file is not evidence that a runtime adapter, orchestrator, or quota monitor works.

## Acceptance criteria

- Claude Code subscription authentication is mandatory; API billing and other providers are rejected.
- Model availability is discovered, not assumed from static aliases or model IDs.
- Haiku/Sonnet/Opus are candidate tiers until verified by runtime.
- Risk floors, scope, skill retrieval, escalation, retries, and approvals are auditable.
- Usage events distinguish measured tokens, estimated API-equivalent cost, and actual subscription allowance.
- Policy changes are versioned, reviewed, and benchmarked.
- Existing Brain, Engineering OS, Agent Intelligence, provider-neutral roles, and installer ownership boundaries remain intact.
- No private Brain content, credentials, raw personal usage exports, server runtime, or deployment secrets enter this repository.

## Out of scope

- Remote AI Hub service, database, worker images, or dashboard application.
- Anthropic API credits or separately billed API execution.
- Grok, Codex, ChatGPT, Cursor, Gemini, or other provider execution in this phase.
- Exact Ultra allowance limits or quota remaining without an authoritative source.
- Autonomous merge, production deployment, or self-modifying routing policies.
